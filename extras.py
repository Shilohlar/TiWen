from engine import *
from PIL import ImageChops,ImageFilter
from datetime import date
import sqlite3,base64,html,urllib.request,urllib.parse,threading,socket,ipaddress,secrets,time
from contextlib import closing
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from xml.etree import ElementTree as ET
def clean(im,level=1,boxes=()):
    im=im.convert('RGB');im.thumbnail((2800,2800))
    r,g,b=im.split();hi=ImageChops.lighter(ImageChops.lighter(r,g),b)
    lo=ImageChops.darker(ImageChops.darker(r,g),b)
    sat=ImageChops.subtract(hi,lo)
    small=hi.copy();small.thumbnail((320,320))
    paper=small.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(3)).resize(im.size)
    contrast=ImageChops.subtract(paper,hi)
    th=[18,62,103][level]
    result=contrast.point(lambda i:255-max(0,min(255,(i-th)*4)))
    result.paste(255,mask=sat.point(lambda i:255 if i>[55,36,24][level] else 0))
    pen=ImageDraw.Draw(result)
    for x,y,a,b in boxes:pen.rectangle((x*im.width,y*im.height,a*im.width,b*im.height),fill=255)
    return result
def topiclist(d):
    return [x.strip() for x in re.split('[、，,;；/]',d.get('tags','')) if x.strip()] or [d['topic']]
def title_for(rows,focus=''):
    def merge(a):
        seq=list(dict.fromkeys(x.strip() for x in a if x.strip()))
        return '、'.join(seq[:2])+('等' if len(seq)>2 else '')
    exam=merge(d['exam'] for d in rows) or '日常练习'
    topics=focus or merge(t for d in rows for t in topiclist(d))
    kind='错题专项训练' if any(d.get('wrong') for d in rows) else '专项训练'
    return date.today().strftime('%Y年%m月%d日')+' · '+exam+' · '+topics+' · '+kind
def safe(name):
    return re.sub(r'[\\/:*?"<>|\x00-\x1f]','_',name)[:88].strip('. ')
def choose(rows,stage,key,limit):
    found=[(n,d) for n,d in rows if d['stage']==stage and (key in topiclist(d) or key==d['topic'])]
    return sorted(found,key=lambda item:(not item[1].get('wrong'),-item[0]))[:limit]
def photo_for(db,n,d):
    if not d.get('scan'):return None
    row=db.execute('select photo from bank where id=?',(n,)).fetchone()
    return clean(Image.open(io.BytesIO(row[0])),d['scan']-1,d.get('boxes',[])) if row and row[0] else None
def pdftext(text):
    pieces=[]
    for i,t in enumerate(text.split('$')):
        if i%2:
            try:
                data=ET.fromstring(convert(t))
                for el in data.iter():
                    if not el.tag.startswith('{http://www.w3.org/1998/Math/MathML}') or not el.tag.split('}')[-1].startswith('m'):raise ValueError()
                    el.attrib.clear()
                pieces.append(ET.tostring(data,encoding='unicode',default_namespace='http://www.w3.org/1998/Math/MathML',method='xml'))
            except Exception:pieces.append(html.escape(t))
        else:pieces.append(html.escape(t).replace('\n','<br>'))
    return ''.join(pieces)
def pdf(rows,path,title):
    exe=next((Path(os.getenv(k,''))/f for k in ['ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA'] for f in ['Microsoft/Edge/Application/msedge.exe','Google/Chrome/Application/chrome.exe'] if (Path(os.getenv(k,''))/f).is_file()),None)
    if not exe:raise ValueError('PDF 导出需要 Microsoft Edge 或 Google Chrome。')
    page=['''<!doctype html><meta charset=utf-8><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:"><style>
    @page{size:A4;margin:19mm 19mm 22mm}body{font:13pt/1.85 "Times New Roman",SimSun;color:#162332;overflow-wrap:anywhere}h1{font: bold 19pt/1.5 "Microsoft YaHei";color:#125e56;border-bottom:2px solid #125e56;padding-bottom:12px}h3{font: bold 10pt "Microsoft YaHei";color:#20665e;break-after:avoid}section{margin:0 0 12mm;break-inside:avoid}img{display:block;max-width:100%;max-height:158mm;margin:4mm auto 0}math{font-family:"Cambria Math";math-style:normal}mi,mn{font-family:"Times New Roman"}</style><h1>'''+html.escape(title)+'</h1>']
    answers=[]
    for i,d in enumerate(rows,1):
        meta=' · '.join(filter(None,(d['exam'],d['source'],d['tags'])))
        page.append(f'<section><h3>{i}　{html.escape(meta)}</h3>'+pdftext(d['body']))
        pic=d.get('_image') or graph(d['draw'])
        if pic:
            b=io.BytesIO();pic.save(b,'PNG')
            page.append('<img style="width:'+('100%' if d.get('_image') else '115mm')+'" src="data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()+'">')
        page.append('</section>')
        if d['answer']:answers.append('<section>'+str(i)+'. '+pdftext(d['answer'])+'</section>')
    if answers:page+=['<h1 style="break-before:page">参考答案</h1>']+answers
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'print.html';f.write_text(''.join(page),'utf8');out=Path(td)/'out.pdf'
        subprocess.run([str(exe),'--headless','--disable-gpu','--no-first-run','--disable-extensions','--disable-background-networking','--user-data-dir='+str(Path(td)/'profile'),'--no-pdf-header-footer','--print-to-pdf='+str(out),f.as_uri()],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=60)
        if not out.exists():raise ValueError('PDF 生成失败，请检查 Edge 或 Chrome。')
        shutil.copyfile(out,path)
def produce(rows,path,answers,fmt,focus=''):
    title=title_for(rows,focus)
    path.mkdir(parents=True,exist_ok=True)
    grades='、'.join(dict.fromkeys(r['stage'] for r in rows))
    detail=question_title(rows[0]) if len(rows)==1 else str(len(rows))+'题'
    exam='、'.join(dict.fromkeys(r['exam'] for r in rows if r.get('exam'))) or '日常练习'
    kind='错题' if any(r.get('wrong') for r in rows) else '练习'
    if len(rows)>1:detail=(focus or '、'.join(dict.fromkeys(r['topic'] for r in rows)))+' · '+kind+str(len(rows))+'题'
    elif rows[0].get('wrong'):detail+=' · 错题'
    stem=safe(' · '.join([date.today().strftime('%Y-%m-%d'),grades,exam[:25],detail[:42]]))
    if not answers:rows=[dict(r,answer='') for r in rows]
    with tempfile.TemporaryDirectory(dir=path) as td:
        tmp=Path(td)/('export.'+fmt)
        (pdf if fmt=='pdf' else word)(rows,tmp,title)
        i=1
        while True:
            out=path/(stem+('（'+str(i)+'）' if i>1 else '')+'.'+fmt)
            try:
                if out.exists():raise FileExistsError
                tmp.rename(out)
                return out
            except FileExistsError:i+=1
def qr(url):
    from reportlab.graphics.barcode.qrencoder import QRCode
    q=QRCode(None,1);q.addData(url);q.make();n=q.getModuleCount();s=6
    image=Image.new('L',((n+8)*s,)*2,255);draw=ImageDraw.Draw(image)
    for y in range(n):
        for x in range(n):
            if q.isDark(y,x):draw.rectangle(((x+4)*s,(y+4)*s,(x+5)*s-1,(y+5)*s-1),fill=0)
    return image
def addresses():
    return list(dict.fromkeys(ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if any(ipaddress.ip_address(ip) in ipaddress.ip_network(net) for net in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'))))
class Link:
    def __init__(self,home,ip):
        self.token=secrets.token_urlsafe(24);self.expiry=time.monotonic()+1800
        self.lock=threading.Lock();self.home=home
        link=self
        class Handler(BaseHTTPRequestHandler):
            timeout=15
            def log_message(self,*args):pass
            def send(self,content,mime='application/json',status=200,name=None):
                self.send_response(status);self.send_header('Content-Type',mime)
                self.send_header('X-Frame-Options','DENY');self.send_header('Referrer-Policy','no-referrer')
                self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
                self.send_header('Content-Length',str(len(content)))
                if name:self.send_header('Content-Disposition',"attachment; filename*=UTF-8''"+urllib.parse.quote(name))
                self.end_headers();self.wfile.write(content)
            def do_GET(self):
                if self.path!='/' or self.headers.get('Host')!=link.host:return self.send_error(404)
                self.send((BASE/'mobile.html').read_text('utf8').replace('__CATS__',json.dumps(cats)).encode(),'text/html; charset=utf-8')
            def do_POST(self):
                if self.headers.get('Host')!=link.host or time.monotonic()>link.expiry or not secrets.compare_digest(self.headers.get('X-Key','').encode(),link.token.encode()):return self.send_error(403)
                if not link.lock.acquire(False):return self.send('操作进行中，请稍后重试'.encode(),'text/plain',409)
                try:
                    length=int(self.headers.get('Content-Length','0'))
                    if not 1<=length<=10000000:raise ValueError('请求过大，请裁剪图片。')
                    data=json.loads(self.rfile.read(length))
                    with closing(sqlite3.connect(home/'题库.sqlite')) as db:
                        if self.path=='/list':
                            rows=[]
                            for n,s in db.execute('select id,info from bank order by id desc'):
                                d=json.loads(s)
                                rows.append(dict(id=n,title=question_title(d),pretty=pdftext(d['body']),**{k:d.get(k) for k in ('stage','topic','tags','body','exam','source','wrong')},pic=bool(d.get('scan') or d.get('draw'))))
                            return self.send(json.dumps(rows).encode())
                        if self.path=='/upload':
                            im=Image.open(io.BytesIO(base64.b64decode(data['img'])),formats=['JPEG','PNG'])
                            if im.width*im.height>12000000:raise ValueError('请裁剪图片后重试')
                            buf=io.BytesIO();im.convert('RGB').save(buf,'JPEG',quality=95)
                            d=dict(title=str(data.get('title','')).strip()[:100],stage=data['stage'],topic=data['topic'],tags=str(data['tags'])[:100],exam=str(data['exam'])[:100],body='',draw=[],answer='',source='手机扫描',scan=2,wrong=bool(data['wrong']))
                            if d['topic'] not in cats[d['stage']]:raise ValueError('分类错误')
                            with db:db.execute('insert into bank(info,photo) values(?,?)',(json.dumps(d,ensure_ascii=False),buf.getvalue()))
                            return self.send(b'true')
                        if self.path not in ('/export','/pic'):raise ValueError('未知操作')
                        ids=list(dict.fromkeys(int(n) for n in data['ids']))
                        if not 1<=len(ids)<=80:raise ValueError('每次请选择 1 至 80 题。')
                        rows=[]
                        for n in ids:
                            d=json.loads(db.execute('select info from bank where id=?',(n,)).fetchone()[0])
                            if d.get('scan'):d['_image']=photo_for(db,n,d)
                            if self.path=='/pic':
                                im=d.get('_image') or graph(d['draw']);im.thumbnail((1200,1200))
                                b=io.BytesIO();im.save(b,'PNG');return self.send(b.getvalue(),'image/png')
                            rows.append(d)
                        fmt=data['fmt']
                        if fmt not in ('pdf','docx'):raise ValueError('请检查导出格式')
                        with tempfile.TemporaryDirectory() as td:
                            out=produce(rows,Path(td),data['answers'],fmt)
                            return self.send(out.read_bytes(),'application/pdf' if fmt=='pdf' else 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',200,out.name)
                except Exception as e:self.send((str(e) if isinstance(e,ValueError) else '操作失败，请检查题目或重试。').encode(),'text/plain; charset=utf-8',400)
                finally:link.lock.release()
        self.http=ThreadingHTTPServer((ip,0),Handler)
        self.host=ip+':'+str(self.http.server_port)
        self.url='http://'+self.host+'/#'+self.token
        threading.Thread(target=self.http.serve_forever,args=(.2,),daemon=True).start()
    def stop(self):
        self.expiry=0;self.http.shutdown();self.http.server_close()
