import os,io,json,sqlite3,base64,subprocess,tempfile,webbrowser,secrets,traceback
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
from datetime import datetime
from collections import defaultdict
from PIL import Image
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml.ns import qn
from contextlib import closing
root=Path(__file__).resolve().parent
data=Path(os.environ.get('MATH_TEST_DIR',root/'我的题库')).resolve()
data.mkdir(exist_ok=True)
db=sqlite3.connect(data/'题库.db')
db.execute('create table if not exists q(id integer primary key autoincrement,stage text,topic text,tag text,body text,answer text,img blob,show int,active int default 1)')
token=secrets.token_hex(24)
def photo(v):
    if not v:return None
    im=Image.open(io.BytesIO(base64.b64decode(v.split(',')[1])))
    im.thumbnail((3000,3000))
    buf=io.BytesIO()
    im.convert('RGB').save(buf,'JPEG',quality=95)
    return buf.getvalue()
def recognize(v):
    with tempfile.TemporaryDirectory(dir=data) as t:
        f=Path(t)/'input.jpg'
        f.write_bytes(photo(v))
        p=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(root/'ocr.ps1'),str(f)],capture_output=True,timeout=45,creationflags=subprocess.CREATE_NO_WINDOW)
        if p.returncode:
            print(p.stderr.decode('utf8','replace'))
            raise ValueError('识别失败，请检查 Windows 中文 OCR 语言包，也可以手动输入。')
        return p.stdout.decode('utf8').strip()
def generate(rows,title,answers,space,path):
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.left_margin=sec.right_margin=Cm(2.4)
    sec.top_margin=sec.bottom_margin=Cm(2.3)
    def para(s,size=12,bold=False,color='203245',at=None):
        p=(at or doc).add_paragraph()
        p.paragraph_format.line_spacing=1.35
        p.paragraph_format.space_after=Pt(8)
        r=p.add_run(s);r.bold=bold;r.font.name='Cambria Math'
        r._element.rPr.rFonts.set(qn('w:eastAsia'),'微软雅黑' if bold else '宋体')
        r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string(color)
        return p
    para(title,20,True,'12665F')
    para('姓名  ______________      日期  ______________                       共 '+str(len(rows))+' 题',10,False,'586878')
    for i,row in enumerate(rows,1):
        _,stage,topic,tag,body,answer,img,show,_=row
        if title=='数学综合练习':
            para(stage+'  /  '+topic,10,True,'12665F').paragraph_format.keep_with_next=True
        p=para(f'{i}.  '+body)
        if show and img:
            p.paragraph_format.keep_with_next=True
            pic=Image.open(io.BytesIO(img))
            p=doc.add_paragraph()
            p.add_run().add_picture(io.BytesIO(img),width=Cm(min(15,13*pic.width/pic.height)))
        p.paragraph_format.space_after=Pt(76 if space else 16)
    if answers and any(row[5] for row in rows):
        para('参考答案与解析',18,True,'12665F').paragraph_format.page_break_before=True
        for i,row in enumerate(rows,1):
            if row[5]:para(f'{i}.  '+row[5])
    doc.save(path)
def api(k,v):
    if k=='ocr':return recognize(v['image'])
    if k=='list':
        return [dict(zip('id stage topic tag body answer has show'.split(),r)) for r in db.execute('select id,stage,topic,tag,body,answer,img is not null,show from q where active=1 order by id desc')]
    if k=='image':
        img=db.execute('select img from q where id=?',(v['id'],)).fetchone()[0]
        return 'data:image/jpeg;base64,'+base64.b64encode(img).decode()
    if k=='save':
        fields=[v[x].strip() for x in ('stage','topic','tag','body','answer')]
        if fields[0] not in ['初中','高中'] or not fields[3] or not fields[1].isalpha() or len(fields[1])>30:raise ValueError('请检查学段、板块与题干。')
        fields.extend([photo(v['image']),int(v['show'])])
        with db:
            if v.get('id'):db.execute('update q set stage=?,topic=?,tag=?,body=?,answer=?,img=?,show=? where id=?',fields+[v['id']])
            else:db.execute('insert into q(stage,topic,tag,body,answer,img,show) values(?,?,?,?,?,?,?)',fields)
        return True
    if k=='hide':
        with db:db.execute('update q set active=? where id=?',(int(v['active']),v['id']))
        return True
    if k=='folder':
        os.startfile(data);return True
    if k=='export':
        groups=defaultdict(list)
        for n in v['ids']:
            r=db.execute('select * from q where id=? and active=1',(n,)).fetchone()
            if r:groups[(r[1],r[2]) if v['split'] else ()].append(r)
        if not groups:raise ValueError('请先选题。')
        out=data/'复习资料'/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        for key,rows in groups.items():
            folder=out/key[0] if key else out
            folder.mkdir(parents=True,exist_ok=True)
            title=' · '.join(key)+'专项练习' if key else '数学综合练习'
            generate(rows,title,v['answers'],v['space'],folder/(title+'.docx'))
        if not os.environ.get('MATH_TEST_DIR'):
            try:os.startfile(out)
            except OSError:pass
        return str(out)
    raise ValueError('未知操作')
class Handler(BaseHTTPRequestHandler):
    timeout=5
    def reply(self,b,m='application/json',status=200):
        self.send_response(status);self.send_header('Content-Type',m+'; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path!='/' or self.headers['Host']!=host:return self.send_error(404)
        self.reply((root/'index.html').read_text('utf8').replace('__TOKEN__',token).encode(),'text/html')
    def do_POST(self):
        if self.headers['Host']!=host or self.headers.get('X-Key')!=token:return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            if size>25000000:raise ValueError('照片太大，请裁剪后重试。')
            result=api(self.path[1:],json.loads(self.rfile.read(size)))
            self.reply(json.dumps(result).encode())
        except Exception as e:
            traceback.print_exc();self.reply(json.dumps(str(e)).encode(),status=400)
if __name__=='__main__':
    server=HTTPServer(('127.0.0.1',0),Handler)
    host='127.0.0.1:'+str(server.server_port)
    print('数学题库运行中，请保留此窗口。退出时关闭本窗口。\nhttp://'+host,flush=True)
    if not os.environ.get('MATH_TEST_DIR'):webbrowser.open('http://'+host)
    server.serve_forever()

