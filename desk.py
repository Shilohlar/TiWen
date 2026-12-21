from engine import *
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from PIL import ImageTk,ImageGrab
import threading,sqlite3,datetime,ctypes
from collections import defaultdict
try:ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:pass
HOME=Path(r'E:\题问')
class Desk:
    def __init__(self,w,home=HOME):
        self.w=w;self.home=home;home.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(home/'题库.sqlite')
        self.db.execute('create table if not exists bank(id integer primary key,info text,photo blob)')
        self.busy=False;self.current=None;self.im=None;self.figure=None;self.dirty=False
        w.title('题问   |   数学备课室');w.geometry('1280x810');w.minsize(1040,700);w.configure(bg='#eef2f5')
        w.option_add('*Font',('Microsoft YaHei UI',10))
        st=ttk.Style();st.theme_use('clam');st.configure('TCombobox',padding=5);st.configure('TEntry',padding=5)
        def pane(parent,color,side='top',fill='x',expand=False,pad=0):
            x=tk.Frame(parent,bg=color);x.pack(side=side,fill=fill,expand=expand,padx=pad,pady=pad);return x
        def label(p,s,col='#183746',size=10,side='left'):
            a=tk.Label(p,text=s,bg=p['bg'],fg=col,font=('Microsoft YaHei UI',size,'bold'));a.pack(side=side,padx=7,pady=5);return a
        def button(p,s,cmd,main=False,side='left'):
            b=tk.Button(p,text=s,command=cmd,relief='flat',bd=0,bg='#087768' if main else '#e5eeef',fg='white' if main else '#184351',activebackground='#bce5df',padx=10,pady=6,cursor='hand2');b.pack(side=side,padx=3,pady=4);return b
        bar=pane(w,'#10383d');label(bar,'  题问    /    数学备课室','white',15)
        button(bar,'＋ 新题',self.new);button(bar,'导入照片',self.pick);button(bar,'粘贴截图',self.paste)
        self.ai=button(bar,'AI 精读 · 去演草',lambda:self.run(True),True)
        button(bar,'保存题目',self.save,True,'right');button(bar,'导出本题 Word',self.single,False,'right')
        bottom=pane(w,'#dfe9ed','bottom');self.msg=label(bottom,'本机题库   ·   '+str(home))
        button(bottom,'打开文件夹',lambda:os.startfile(home),False,'right')
        main=pane(w,'#eef2f5',fill='both',expand=True,pad=8)
        left=pane(main,'white','left','y');label(pane(left,'white'),'我的题库',size=13)
        self.search=tk.StringVar();entry=ttk.Entry(left,textvariable=self.search,width=24);entry.pack(fill='x',padx=8)
        label(pane(left,'white'),'搜索考试、来源、考点或题干','#627a82',9)
        self.list=tk.Listbox(left,selectmode='extended',exportselection=False,width=24,relief='flat',bg='#f3f7f8',fg='#153c48',selectbackground='#087768',activestyle='none',highlightthickness=0)
        self.list.pack(fill='both',expand=True,padx=7);self.list.bind('<Double-1>',self.openrow)
        self.search.trace_add('write',lambda *_:self.refresh())
        label(pane(left,'white'),'双击编辑 · Ctrl / Shift 多选','#627a82',9)
        button(pane(left,'white'),'全选搜索结果',lambda:self.list.select_set(0,'end'))
        button(pane(left,'white'),'按板块导出所选',lambda:self.batch(True),True)
        button(pane(left,'white'),'合并所选为一卷',lambda:self.batch(False))
        panel=tk.PanedWindow(main,orient='horizontal',bg='#eef2f5',sashwidth=9,bd=0);panel.pack(fill='both',expand=True,padx=8)
        media=tk.Frame(panel,bg='white');edit=tk.Frame(panel,bg='white')
        panel.add(media,minsize=310,width=470);panel.add(edit,minsize=450)
        ctl=pane(media,'white');self.view='原图'
        for x in ['原图','净图']:button(ctl,x,lambda k=x:self.switch(k))
        button(ctl,'放大',self.zoom);button(ctl,'旋转',self.rotate);button(ctl,'离线识别',lambda:self.run(False))
        self.canvas=tk.Canvas(media,bg='#f0f6f5',highlightthickness=0,width=280,height=280);self.canvas.pack(fill='both',expand=True,padx=8)
        self.canvas.bind('<Configure>',lambda e:self.paint());self.canvas.bind('<Double-1>',lambda e:self.zoom())
        label(pane(media,'white'),'净图仅显示重绘配图，题干见右侧。','#497479',9)
        self.note=tk.Label(media,bg='#fff6e2',fg='#885617',anchor='w',justify='left',wraplength=310,padx=10,pady=10);self.note.pack(fill='x',padx=8,pady=7)
        self.v={k:tk.StringVar() for k in ['stage','topic','tags','exam','source']}
        line=pane(edit,'white');label(line,'题目归档',size=13)
        for k,opts,l in [('stage',list(cats),6),('topic',cats['初中'],18)]:
            c=ttk.Combobox(line,textvariable=self.v[k],values=opts,state='readonly',width=l);c.pack(side='left',padx=5)
            if k=='stage':c.bind('<<ComboboxSelected>>',lambda e:self.topics())
            else:self.topic=c
        for k,name in [('tags','知识点'),('exam','考试名称'),('source','题目来源')]:
            line=pane(edit,'white');label(line,name).configure(width=7,anchor='w')
            ttk.Entry(line,textvariable=self.v[k]).pack(side='left',fill='x',expand=True,padx=8,pady=3)
        label(pane(edit,'white'),'题干   /   公式用 $...$ 包住，导出后可在 Word 中编辑','#306467',10)
        def area(h):
            x=tk.Text(edit,height=h,width=32,wrap='char',undo=True,relief='flat',highlightthickness=1,highlightbackground='#cedde0',highlightcolor='#008574',padx=10,pady=8,font=('Microsoft YaHei UI',11))
            x.pack(fill='both',expand=True,padx=9,pady=3);x.bind('<<Modified>>',self.changed);return x
        self.body=area(8);self.focus=self.body
        tools=pane(edit,'white')
        for name,f in [('分式',r'$\frac{a}{b}$'),('根号',r'$\sqrt{x}$'),('平方','$x^2$'),('下标','$a_{n}$'),('角',r'$\angle ABC$'),('公式','$x$')]:
            button(tools,name,lambda z=f:self.focus.insert('insert',z))
        label(pane(edit,'white'),'答案与解析   /   选填，导出时另起一页')
        self.answer=area(3)
        for a in [self.body,self.answer]:a.bind('<FocusIn>',lambda e:setattr(self,'focus',e.widget))
        for v in self.v.values():v.trace_add('write',lambda *_:setattr(self,'dirty',True))
        w.protocol('WM_DELETE_WINDOW',lambda:w.destroy() if self.ok() else None)
        w.bind('<Control-s>',lambda e:self.save())
        w.report_callback_exception=lambda t,e,tb:messagebox.showerror('题问',str(e))
        self.refresh();self.fill({})
    def changed(self,e):
        if e.widget.edit_modified():self.dirty=True;e.widget.edit_modified(False)
    def ok(self):
        if self.busy:messagebox.showinfo('题问','正在识别，请稍候。');return False
        return not self.dirty or messagebox.askyesno('题问','当前题目尚未保存，放弃修改？')
    def topics(self):
        vals=cats[self.v['stage'].get()];self.topic['values']=vals
        if self.v['topic'].get() not in vals:self.v['topic'].set(vals[0])
    def fill(self,d):
        for k,v in self.v.items():v.set(d.get(k,'') or '')
        if self.v['stage'].get() not in cats:self.v['stage'].set('初中')
        self.topics()
        for k,a in [('body',self.body),('answer',self.answer)]:
            a.delete('1.0','end');a.insert('1.0',d.get(k,'') or '');a.edit_reset();a.edit_modified(False)
        self.draw=d.get('draw',[]);self.warn=d.get('warn','')
        try:self.figure=graph(self.draw)
        except Exception as e:self.figure=None;self.draw=[];self.warn='重绘失败，请重试。'+str(e)
        self.note.config(text=self.warn or '请核对数字、公式和图形。AI 精读会将当前照片发给 Codex，可能消耗额度。')
        self.switch('净图' if self.figure else '原图');self.dirty=False
    def new(self,im=None):
        if not self.ok():return
        self.current=None;self.im=im;self.fill({});self.dirty=im is not None
        self.msg.config(text='点击 AI 精读识别当前题目' if im else '新题 · 可手动输入或导入单题照片')
    def pick(self):
        f=filedialog.askopenfilename(filetypes=[('照片','*.jpg *.png *.jpeg *.bmp *.webp'),('全部','*.*')])
        if f:self.new(ImageOps.exif_transpose(Image.open(f)).convert('RGB'))
    def paste(self):
        im=ImageGrab.grabclipboard()
        if isinstance(im,Image.Image):self.new(im.convert('RGB'))
        else:messagebox.showinfo('题问','剪贴板里没有图片，可先用 Win + Shift + S 截图。')
    def rotate(self):
        if self.im and not self.busy:self.im=self.im.transpose(Image.Transpose.ROTATE_270);self.switch('原图');self.dirty=True
    def switch(self,k):self.view=k;self.paint()
    def paint(self):
        c=self.canvas;c.delete('all');w,h=c.winfo_width(),c.winfo_height()
        im=self.im if self.view=='原图' else self.figure
        if im is None:
            c.create_text(w/2,h/2,text='导入单题照片或粘贴截图\n\n点击 AI 精读开始整理' if self.view=='原图' else '本题没有重绘配图',justify='center',fill='#48716f',font=('Microsoft YaHei UI',12));return
        scale=min(max(1,w-12)/im.width,max(1,h-12)/im.height)
        self.photo=ImageTk.PhotoImage(im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.Resampling.LANCZOS))
        c.create_image(w/2,h/2,image=self.photo)
    def zoom(self):
        im=self.im if self.view=='原图' else self.figure
        if im:
            win=tk.Toplevel(self.w);win.title(self.view+' · 拖动查看');c=tk.Canvas(win,width=min(im.width,1150),height=min(im.height,760));c.pack(expand=True,fill='both')
            c.pic=ImageTk.PhotoImage(im);c.create_image(0,0,anchor='nw',image=c.pic);c.config(scrollregion=c.bbox('all'))
            c.bind('<Button-1>',lambda e:c.scan_mark(e.x,e.y));c.bind('<B1-Motion>',lambda e:c.scan_dragto(e.x,e.y,gain=1))
    def run(self,online):
        if self.busy:return
        if not self.im:return messagebox.showinfo('题问','请先导入照片。')
        old=self.info()
        if old['body'] and not messagebox.askyesno('重新识别','识别完成后会替换当前题干，继续？'):return
        self.busy=True;self.ai.config(state='disabled');self.msg.config(text='正在精读题图并重绘，请稍候…' if online else '正在离线识别…')
        def finish(d,error):
            self.busy=False;self.ai.config(state='normal');self.msg.config(text='识别未完成' if error else '已识别 · 校对后请保存')
            if error:return messagebox.showerror('识别失败',error)
            cur=self.info()
            if cur!=old and not messagebox.askyesno('题问','识别期间内容有修改，仍使用识别结果？'):return
            for k in ['exam','source','answer']:
                if cur[k]:d[k]=cur[k]
            self.fill({**cur,**d});self.dirty=True
        def task():
            try:d=read_image(self.im,online);self.w.after(0,finish,d,None)
            except Exception as e:self.w.after(0,finish,None,str(e))
        threading.Thread(target=task,daemon=True).start()
    def info(self):
        return dict(**{k:v.get().strip() for k,v in self.v.items()},body=self.body.get('1.0','end').strip(),answer=self.answer.get('1.0','end').strip(),warn=self.warn,draw=self.draw)
    def save(self):
        if self.busy:return
        d=self.info()
        if not d['body']:return messagebox.showinfo('题问','请先录入题干。')
        buf=io.BytesIO()
        if self.im:self.im.save(buf,'PNG')
        with self.db:
            cur=self.db.execute('insert or replace into bank values(?,?,?)',(self.current,json.dumps(d,ensure_ascii=False),buf.getvalue()))
            self.current=cur.lastrowid
        self.dirty=False;self.refresh();self.msg.config(text='已保存  #'+str(self.current)+'   '+d['stage']+' / '+d['topic'])
    def refresh(self):
        self.list.delete(0,'end');self.rows=[]
        for n,v in self.db.execute('select id,info from bank order by id desc'):
            d=json.loads(v)
            if self.search.get().strip().lower() in v.lower():
                self.rows.append((n,d));self.list.insert('end',str(n)+'  '+d['stage']+' · '+(d['tags'] or d['topic'])[:10]+'  '+d['body'][:14])
    def openrow(self,e):
        if not self.list.curselection() or not self.ok():return
        self.current,d=self.rows[self.list.curselection()[0]];b=self.db.execute('select photo from bank where id=?',(self.current,)).fetchone()[0]
        self.im=Image.open(io.BytesIO(b)).copy() if b else None;self.fill(d);self.msg.config(text='编辑题目 #'+str(self.current))
    def target(self):
        return self.home/'复习资料'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    def single(self):
        d=self.info()
        if not d['body']:return messagebox.showinfo('题问','请先录入题干。')
        path=self.target()/d['stage']/d['topic'];path.mkdir(parents=True)
        f=path/'单题.docx';word([d],f,d['stage']+' · '+d['topic']);os.startfile(path)
    def batch(self,split):
        groups=defaultdict(list)
        for i in self.list.curselection():
            d=self.rows[i][1];groups[(d['stage'],d['topic']) if split else ()].append(d)
        if not groups:return messagebox.showinfo('题问','请先在左侧选择已保存的题目。')
        base=self.target()
        for k,rows in groups.items():
            path=base/k[0] if k else base;path.mkdir(parents=True,exist_ok=True)
            title=' · '.join(k)+'专项练习' if k else '数学综合练习'
            word(rows,path/(title+'.docx'),title)
        os.startfile(base)
if __name__=='__main__':
    w=tk.Tk()
    if '--self-test' in sys.argv:
        w.withdraw()
        with tempfile.TemporaryDirectory() as tmp:
            app=Desk(w,Path(tmp))
            app.fill(dict(body=r'求 $\frac{x^2}{\sqrt{2}}$',draw=[['C',500,300,100],['T',500,300,'O']]))
            w.update();app.save();f=Path(tmp)/'test.docx';word([app.info()],f,'自检')
            assert '<m:f>' in Document(f)._element.xml and len(Document(f).inline_shapes)==1
            app.db.close();w.destroy()
    else:
        app=Desk(w);w.state('zoomed');w.mainloop()
