from extras import *
from import_ui import Imports
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from PIL import ImageTk,ImageGrab
import threading,sqlite3,datetime,ctypes
from collections import defaultdict
try:ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:pass
HOME=Path(sys.executable).parent if getattr(sys,'frozen',False) else BASE
class BankView(ttk.Treeview):
    def __init__(self,parent,scroll):
        from tkinter.font import Font
        self.font=Font(family='Microsoft YaHei UI',size=10)
        style=ttk.Style()
        style.configure('Bank.Treeview',rowheight=self.font.metrics('linespace')*2+14,font=self.font,background='#f4f8f9',foreground='#143d41',fieldbackground='#f4f8f9',borderwidth=0,indent=0)
        style.map('Bank.Treeview',background=[('selected','#087768')],foreground=[('selected','white')])
        super().__init__(parent,show='tree',selectmode='extended',style='Bank.Treeview',yscrollcommand=scroll.set)
        self.column('#0',width=max(218,self.font.measure('题'*15)+28),stretch=True,minwidth=150)
        self.tag_configure('alt',background='#e8f1f1')
    def curselection(self):
        return sorted(int(i) for i in self.selection())
    def select_set(self,a,b=None):
        stop=len(self.get_children()) if b=='end' else (a if b is None else b)+1
        self.selection_set([str(i) for i in range(a,stop)])
    def add_row(self,index,n,d,only):
        def fit(t):
            cut=t[:70]
            width=self.column('#0','width')-28
            if self.font.measure(cut)<=width:return cut
            while cut and self.font.measure(cut+'…')>width:cut=cut[:-1]
            return cut+'…'
        title=question_title(d)
        number=re.match(r'^\s*(?:第\s*)?(\d{1,3})\s*(?:题|[.．、:：])',d.get('body',''))
        short='第'+number[1]+'题' if number else '#'+str(n)
        role='变式' if d.get('group') else ('原题' if only else '')
        line=' · '.join(filter(None,['错题' if d.get('wrong') else '',d['stage'],d['topic'],role,short]))
        self.insert('','end',iid=str(index),text=fit(title)+'\n'+fit(line),tags=('alt',) if index%2 else ())
class Desk(Imports):
    def __init__(self,w,home=HOME):
        self.w=w;self.home=home;home.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(home/'题库.sqlite')
        self.db.execute('create table if not exists bank(id integer primary key,info text,photo blob)')
        self.busy=False;self.current=None;self.im=None;self.figure=None;self.dirty=False
        w.title('题问  3.2   |   数学备课室');w.geometry('1280x810');w.minsize(1024,650);w.configure(bg='#eef2f5')
        if float(w.tk.call('tk','scaling'))>w.winfo_screenwidth()/830:w.tk.call('tk','scaling',max(1.18,w.winfo_screenwidth()/830))
        w.option_add('*Font',('Microsoft YaHei UI',10))
        st=ttk.Style();st.theme_use('clam');st.configure('TCombobox',padding=5);st.configure('TEntry',padding=5)
        def pane(parent,color,side='top',fill='x',expand=False,pad=0):
            x=tk.Frame(parent,bg=color);x.pack(side=side,fill=fill,expand=expand,padx=pad,pady=pad);return x
        def label(p,s,col='#183746',size=10,side='left'):
            a=tk.Label(p,text=s,bg=p['bg'],fg=col,font=('Microsoft YaHei UI',size,'bold'));a.pack(side=side,padx=7,pady=5);return a
        def button(p,s,cmd,main=False,side='left'):
            b=tk.Button(p,text=s,command=cmd,relief='flat',bd=0,bg='#087768' if main else '#e5eeef',fg='white' if main else '#184351',activebackground='#bce5df',padx=10,pady=6,cursor='hand2');b.pack(side=side,padx=3,pady=4);return b
        bar=pane(w,'#10383d')
        label(bar,'  题问  ','white',16)
        def divider():
            tk.Frame(bar,bg='#567273',width=1,height=24).pack(side='left',padx=9)
        def menu(parent,name,items,side='left'):
            m=tk.Menubutton(parent,text=name+' ▾',bg='#e5eeef',fg='#184351',activebackground='#bce5df',relief='flat',bd=0,padx=10,pady=6,cursor='hand2')
            options=tk.Menu(m,tearoff=False)
            for title,fn in items:
                if title:options.add_command(label=title,command=fn)
                else:options.add_separator()
            m.config(menu=options);m.pack(side=side,padx=3,pady=4);return m
        self.action=button;self.menu=menu
        button(bar,'新建',self.new);menu(bar,'导入',[('单题图片',self.pick),('全卷导入 · 自动找错题',self.import_exam),('当前题答案',self.import_answer)]);button(bar,'粘贴截图',self.paste)
        divider()
        self.ai=button(bar,'AI 识题',lambda:self.run(True),True)
        self.solve=button(bar,'AI 解答',lambda:self.assist())
        self.similar=button(bar,'相似题',self.options)
        button(bar,'手机连接',self.phone)
        menu(bar,'更多',[('换机与 AI 设置',self.setup),('离线扫描去手写',self.scanner),('离线文字识别',lambda:self.run(False)),('旋转原图',self.rotate),('放大图片',self.zoom),('',None),('打开资料夹',lambda:os.startfile(home)),('使用说明',self.help)],'right')
        menu(bar,'导出',[('打开复习资料',lambda:os.startfile(self.target())),('',None),('专项训练（错题优先）',self.training),('当前题目',self.single),('整组相似题（含原题）',self.export_group),('',None),('所选题目合成一卷',lambda:self.batch(False)),('所选题目按板块分卷',lambda:self.batch(True))],'right')
        button(bar,'保存',self.save,True,'right')
        bottom=pane(w,'#dfe9ed','bottom')
        self.msg=label(bottom,'Ctrl + V 粘贴截图    /    Ctrl + S 保存    /    '+str(home))
        self.include=tk.BooleanVar(value=True)
        self.fmt=ttk.Combobox(bottom,values=['Word','PDF'],state='readonly',width=7)
        self.fmt.current(0);self.fmt.pack(side='right',padx=10)
        tk.Checkbutton(bottom,text='导出时附答案',variable=self.include,bg='#dfe9ed',activebackground='#dfe9ed').pack(side='right',padx=12)
        main=pane(w,'#eef2f5',fill='both',expand=True,pad=9)
        left=pane(main,'white','left','y')
        line=pane(left,'white');self.count=label(line,'题库',size=12)
        button(line,'全选',lambda:self.list.select_set(0,'end'),False,'right')
        self.search=tk.StringVar();entry=ttk.Entry(left,textvariable=self.search,width=24);entry.pack(fill='x',padx=8)
        label(pane(left,'white'),'搜索标题、考点、题干或来源','#627a82',9)
        self.stage_filter=ttk.Combobox(left,state='readonly',values=['全部学段',*cats],width=12)
        self.stage_filter.current(0);self.stage_filter.pack(fill='x',padx=8)
        self.stage_filter.bind('<<ComboboxSelected>>',lambda e:self.refresh())
        self.only=tk.BooleanVar(value=False)
        tk.Checkbutton(left,text='只看当前相似题组',variable=self.only,command=self.refresh,bg='white',activebackground='white',fg='#075f55').pack(anchor='w',padx=6,pady=4)
        menu(pane(left,'white'),'错题与组卷',[('所选标为错题',lambda:self.mark(True)),('所选取消错题',lambda:self.mark(False)),('专项训练（错题优先）',self.training),('刷新题库',self.refresh)])
        holder=pane(left,'white',fill='both',expand=True)
        scroll=ttk.Scrollbar(holder);scroll.pack(side='right',fill='y')
        self.list=BankView(holder,scroll)
        scroll.config(command=self.list.yview)
        self.list.pack(fill='both',expand=True,padx=5);self.list.bind('<Double-1>',self.openrow)
        self.list.bind('<Return>',self.openrow)
        self.list.bind('<<TreeviewSelect>>',self.selection_note)
        self.search.trace_add('write',lambda *_:self.refresh())
        label(pane(left,'white'),'双击编辑   ·   Ctrl / Shift 多选','#627a82',9)
        panel=tk.PanedWindow(main,orient='horizontal',bg='#eef2f5',sashwidth=9,bd=0);panel.pack(fill='both',expand=True,padx=8)
        media=tk.Frame(panel,bg='white');edit=tk.Frame(panel,bg='white')
        panel.add(media,minsize=270,width=430,stretch='always');panel.add(edit,minsize=420,stretch='always')
        ctl=pane(media,'white');self.view='原图'
        self.views={x:button(ctl,x,lambda k=x:self.switch(k)) for x in ['原图','净图']}
        button(ctl,'扫描去手写',self.scanner,False,'right')
        self.canvas=tk.Canvas(media,bg='#f0f6f5',highlightthickness=0,width=250,height=220);self.canvas.pack(fill='both',expand=True,padx=8)
        self.canvas.bind('<Configure>',lambda e:self.paint());self.canvas.bind('<Double-1>',lambda e:self.zoom())
        self.note=tk.Label(media,bg='#fff6e2',fg='#885617',anchor='w',justify='left',wraplength=280,padx=10,pady=10);self.note.pack(fill='x',padx=8,pady=7)
        media.bind('<Configure>',lambda e:self.note.config(wraplength=max(200,e.width-40)))
        self.v={k:tk.StringVar() for k in ['stage','topic','title','tags','exam','source']}
        line=pane(edit,'white');label(line,'归档',size=12)
        for k,opts,l in [('stage',list(cats),6),('topic',cats['初中'],17)]:
            c=ttk.Combobox(line,textvariable=self.v[k],values=opts,state='readonly',width=l);c.pack(side='left',padx=5,pady=6)
            if k=='stage':c.bind('<<ComboboxSelected>>',lambda e:self.topics())
            else:self.topic=c
        self.wrong=tk.BooleanVar(value=False)
        tk.Checkbutton(line,text='错题',variable=self.wrong,bg='white',fg='#ae4a16',command=lambda:setattr(self,'dirty',True)).pack(side='right',padx=8)
        for k,name in [('title','题目标题'),('tags','知识点'),('exam','考试名称'),('source','题目来源')]:
            line=pane(edit,'white');label(line,name).configure(width=7,anchor='w')
            ttk.Entry(line,textvariable=self.v[k]).pack(side='left',fill='x',expand=True,padx=8,pady=3)
        row=pane(edit,'white');label(row,'题干',size=12)
        menu(row,'插入公式',[(name,lambda z=f:self.focus.insert('insert',z)) for name,f in [('分式',r'$\frac{a}{b}$'),('根号',r'$\sqrt{x}$'),('平方','$x^2$'),('下标','$a_{n}$'),('角',r'$\angle ABC$'),('自定义公式','$x$')]],'right')
        def area(h):
            frame=pane(edit,'white',fill='both',expand=True,pad=6)
            sc=ttk.Scrollbar(frame);sc.pack(side='right',fill='y')
            x=tk.Text(frame,height=h,width=28,wrap='char',undo=True,relief='flat',highlightthickness=1,highlightbackground='#cedde0',highlightcolor='#008574',padx=10,pady=8,spacing2=3,font=('Times New Roman',13),yscrollcommand=sc.set)
            sc.config(command=x.yview)
            x.pack(fill='both',expand=True);x.bind('<<Modified>>',self.changed);return x
        self.body=area(5);self.focus=self.body
        answers=pane(edit,'white');label(answers,'参考答案与解析',size=12)
        menu(answers,'导入答案',[('文件或图片',self.import_answer),('剪贴板截图或文字',lambda:self.import_answer(True))],'right')
        self.answer=area(4)

        for a in [self.body,self.answer]:a.bind('<FocusIn>',lambda e:setattr(self,'focus',e.widget))
        for v in self.v.values():v.trace_add('write',lambda *_:setattr(self,'dirty',True))
        w.protocol('WM_DELETE_WINDOW',lambda:w.destroy() if self.ok() else None)
        w.bind('<Control-s>',lambda e:self.save())
        self.bind_paste(w)
        w.bind_class('QuestionPaste','<Control-v>',self.paste)
        w.bind_class('QuestionPaste','<<Paste>>',self.paste)
        w.report_callback_exception=lambda t,e,tb:messagebox.showerror('题问',str(e))
        self.refresh();self.fill({})
        pref=home/'偏好.json'
        if pref.exists():
            try:provider.update(json.loads(pref.read_text('utf8')))
            except ValueError:pass
        if provider['mode']=='Codex':
            try:ai_command()
            except ValueError:provider['mode']='离线扫描'
        self.mode()
        if provider['mode']=='离线扫描' and not pref.exists() and home==HOME:self.w.after(500,self.setup)
    def changed(self,e):
        if e.widget.edit_modified():self.dirty=True;e.widget.edit_modified(False)
    def ok(self):
        if self.busy:messagebox.showinfo('题问','当前有任务正在进行，请稍候。');return False
        return not self.dirty or messagebox.askyesno('题问','当前题目尚未保存，放弃修改？')
    def topics(self):
        vals=cats[self.v['stage'].get()];self.topic['values']=vals
        if self.v['topic'].get() not in vals:self.v['topic'].set(vals[0])
    def fill(self,d):
        for k,v in self.v.items():v.set(d.get(k,'') or '')
        if not self.v['title'].get() and (d.get('tags') or d.get('body')):self.v['title'].set(question_title(d))
        if self.v['stage'].get() not in cats:self.v['stage'].set('初中')
        self.topics()
        for k,a in [('body',self.body),('answer',self.answer)]:
            a.delete('1.0','end');a.insert('1.0',d.get(k,'') or '');a.edit_reset();a.edit_modified(False)
        self.group=d.get('group');self.draw=d.get('draw',[]);self.warn=d.get('warn','')
        self.wrong.set(bool(d.get('wrong')))
        self.scan=d.get('scan',0);self.boxes=d.get('boxes',[])
        try:self.figure=clean(self.im,self.scan-1,self.boxes) if self.scan and self.im else graph(self.draw)
        except Exception as e:self.figure=None;self.draw=[];self.warn='重绘失败，请重试。'+str(e)
        self.note.config(text=self.warn or '离线扫描可淡化彩笔和浅色铅笔。请核对净图，双击可放大。AI 操作会将题目发给所选服务。')
        self.switch('净图' if self.figure else '原图');self.dirty=False
    def new(self,im=None):
        if not self.ok():return
        self.current=None;self.im=im;self.only.set(False);self.fill({'stage':self.stage_filter.get()});self.refresh();self.dirty=im is not None
        self.msg.config(text='请选择识题或扫描去手写' if im else '新题 · 可手动输入或导入单题照片')
    def pick(self):
        f=filedialog.askopenfilename(filetypes=[('照片','*.jpg *.png *.jpeg *.bmp *.webp'),('全部','*.*')])
        if f:self.new(ImageOps.exif_transpose(Image.open(f)).convert('RGB'))
    def setup(self):
        if self.busy:return
        win=tk.Toplevel(self.w);win.title('换机与 AI 设置');win.transient(self.w);win.grab_set()
        f=tk.Frame(win,padx=22,pady=16);f.pack()
        tk.Label(f,text='选择识题方式',font=('Microsoft YaHei UI',14,'bold')).pack(anchor='w')
        tk.Label(f,text='离线扫描无需安装 GPT 或技能包。复制整个题问文件夹即可换机。\nCodex 模式需本机已安装并登录 Codex。其他 AI 需支持 Chat Completions，\n识图还需要视觉模型。仅在你点击 AI 功能时发送当前题目。',justify='left').pack(anchor='w',pady=10)
        vars={}
        for k,name in [('mode','使用方式'),('url','接口根地址（含 /v1）'),('model','模型名称'),('key','密钥（仅本次运行）')]:
            line=tk.Frame(f);line.pack(fill='x',pady=4)
            tk.Label(line,text=name,width=20,anchor='w').pack(side='left')
            v=vars[k]=tk.StringVar(value=provider[k])
            entry=ttk.Combobox(line,textvariable=v,state='readonly',values=['离线扫描','Codex','兼容接口']) if k=='mode' else ttk.Entry(line,textvariable=v,show='•' if k=='key' else '')
            entry.pack(fill='x',expand=True)
        def accept():
            vals={k:v.get().strip() for k,v in vars.items()}
            if vals['mode']=='兼容接口':
                if not vals['model'] or not vals['url']:return messagebox.showinfo('请填写','需要接口地址和模型名称。',parent=win)
                if not messagebox.askyesno('确认模型服务','识题将发送图片，解答与出题将发送题干和考点到\n'+vals['url']+'\n请确认服务可信。',parent=win):return
            provider.update(vals)
            (self.home/'偏好.json').write_text(json.dumps({k:v for k,v in vals.items() if k!='key'}),'utf8')
            self.mode();win.destroy()
        actions=tk.Frame(f);actions.pack(fill='x',pady=8)
        self.action(actions,'应用',accept,True,'right')
        self.action(actions,'打开 Codex 官网',lambda:os.startfile('https://chatgpt.com/codex'))
        self.center(win)
    def mode(self):
        offline=provider['mode']=='离线扫描'
        self.ai.config(text='离线扫描' if offline else 'AI 识题',command=self.scanner if offline else lambda:self.run(True))
        self.msg.config(text=provider['mode']+'　·　更多 → 换机与 AI 设置　·　Ctrl + V 粘贴截图')
    def scanner(self):
        if self.busy:return
        if not self.im:return messagebox.showinfo('离线扫描','请先导入或粘贴一张单题图片。')
        win=tk.Toplevel(self.w);win.title('离线扫描 · 框选擦除');win.transient(self.w);win.grab_set()
        win.geometry('%dx%d'%(min(980,self.w.winfo_screenwidth()-80),min(740,self.w.winfo_screenheight()-90)))
        bar=tk.Frame(win);bar.pack(fill='x',pady=6)
        pick=ttk.Combobox(bar,values=['保留浅色印刷','去彩笔和浅铅笔','加强去铅笔'],state='readonly',width=17)
        pick.current((self.scan or 2)-1);pick.pack(side='left',padx=6)
        boxes=list(self.boxes)
        canvas=tk.Canvas(win,bg='#dce6e7',highlightthickness=0)
        tk.Label(win,text='在下图拖动方框擦除残笔。黑笔和印刷线重叠处需人工核对。应用后净图会随题导出。').pack(pady=4)
        canvas.pack(fill='both',expand=True)
        src=self.im.copy();src.thumbnail((1800,1800))
        state={}
        def show(*_):
            img=clean(src,pick.current(),boxes)
            w,h=canvas.winfo_width(),canvas.winfo_height()
            if min(w,h)<5:return
            k=min(w/img.width,h/img.height);a,b=max(1,int(k*img.width)),max(1,int(k*img.height))
            state.update(x=(w-a)//2,y=(h-b)//2,w=a,h=b)
            canvas.pic=ImageTk.PhotoImage(img.resize((a,b),Image.Resampling.LANCZOS))
            canvas.delete('all');canvas.create_image(w/2,h/2,image=canvas.pic)
        def start(e):state.update(start=(e.x,e.y))
        def drag(e):
            if 'start' in state:
                canvas.delete('box');canvas.create_rectangle(*state['start'],e.x,e.y,tags='box',outline='#da5628',width=2)
        def end(e):
            if 'start' not in state:return
            x,y=state.pop('start')
            def norm(v,axis,side):return max(0,min(1,(v-state[axis])/state[side]))
            l,r=sorted(norm(i,'x','w') for i in (x,e.x));t,b=sorted(norm(i,'y','h') for i in (y,e.y))
            if r-l>.002 and b-t>.002:boxes.append([l,t,r,b])
            show()
        def apply(enabled):
            self.scan=pick.current()+1 if enabled else 0;self.boxes=boxes if enabled else []
            self.figure=clean(self.im,self.scan-1,self.boxes) if enabled else graph(self.draw)
            self.switch('净图' if self.figure else '原图');self.dirty=True;win.destroy()
            self.msg.config(text='扫描图可直接保存，或从更多菜单提取文字。' if enabled else '已取消扫描配图。')
        canvas.bind('<Configure>',show);pick.bind('<<ComboboxSelected>>',show)
        canvas.bind('<Button-1>',start);canvas.bind('<B1-Motion>',drag);canvas.bind('<ButtonRelease-1>',end)
        self.action(bar,'撤销框选',lambda:(boxes.pop(),show()) if boxes else None)
        self.action(bar,'不附扫描图',lambda:apply(False))
        self.action(bar,'应用净图',lambda:apply(True),True,'right')
        self.center(win)
    def phone(self):
        if getattr(self,'bridge',None):self.phonewin.lift();return
        ips=addresses()
        if not ips:return messagebox.showinfo('手机连接','未发现局域网地址，请连接可信 Wi-Fi 后重试。')
        win=self.phonewin=tk.Toplevel(self.w);win.title('手机连接');win.transient(self.w)
        f=tk.Frame(win,padx=16,pady=12);f.pack()
        tk.Label(f,text='手机与电脑连接同一 Wi-Fi',font=('Microsoft YaHei UI',13,'bold')).pack()
        tk.Label(f,text='仅在可信的私人网络中开启。局域网 HTTP 连接未加密。\n持码者能查看题库、下载题卷和添加照片。请勿分享二维码。',justify='left').pack(pady=8)
        row=tk.Frame(f);row.pack()
        ip=ttk.Combobox(row,values=ips,state='readonly',width=18);ip.current(0);ip.pack(side='left')
        pic=tk.Label(f);pic.pack();link=tk.Entry(f,width=55);link.pack(pady=6)
        tk.Label(f,text='用手机相机扫码或复制链接到浏览器。30 分钟后自动关闭。\n如遇防火墙提示，仅在可信专用网络允许。关闭此窗口即断开。').pack()
        def close():
            if getattr(self,'bridge',None):self.bridge.stop();self.bridge=None
            win.destroy();self.refresh()
        def begin():
            if getattr(self,'bridge',None):return
            self.bridge=Link(self.home,ip.get())
            win.after(1800000,close)
            win.protocol('WM_DELETE_WINDOW',close)
            start.config(state='disabled');ip.config(state='disabled')
            link.insert(0,self.bridge.url);link.config(state='readonly')
            pic.image=ImageTk.PhotoImage(qr(self.bridge.url));pic.config(image=pic.image)
            self.center(win)
        start=self.action(row,'开启连接',begin,True)
        self.action(f,'断开并关闭',close,False,'right')
        self.center(win)
    def mark(self,val):
        ids=[self.rows[i][0] for i in self.list.curselection()]
        if not ids:return messagebox.showinfo('标记错题','请先在左侧选择已保存的题目。')
        with self.db:
            for n in ids:
                d=json.loads(self.db.execute('select info from bank where id=?',(n,)).fetchone()[0])
                d['wrong']=val;self.db.execute('update bank set info=? where id=?',(json.dumps(d,ensure_ascii=False),n))
                if n==self.current:self.wrong.set(val)
        self.refresh();self.msg.config(text='已更新 '+str(len(ids))+' 道题的错题标记。')
    def training(self):
        pool=[(n,json.loads(s)) for n,s in self.db.execute('select id,info from bank order by id desc')]
        if not pool:return messagebox.showinfo('专项训练','请先保存题目并勾选错题。')
        win=tk.Toplevel(self.w);win.title('专项训练 · 错题优先');win.transient(self.w);win.grab_set()
        f=tk.Frame(win,padx=18,pady=14);f.pack()
        tk.Label(f,text='优先选已标记错题，再用同考点的练习补齐。').pack()
        grade=ttk.Combobox(f,values=list(dict.fromkeys(d['stage'] for _,d in pool)),state='readonly')
        grade.current(0);grade.pack(fill='x',pady=6)
        key=ttk.Combobox(f,state='readonly',width=32);key.pack(fill='x')
        line=tk.Frame(f);line.pack(pady=8)
        tk.Label(line,text='题量').pack(side='left')
        num=ttk.Combobox(line,values=[str(i) for i in range(1,81)],width=6,state='readonly');num.current(9);num.pack(side='left')
        fmt=ttk.Combobox(line,values=['Word','PDF'],width=9,state='readonly');fmt.current(self.fmt.current());fmt.pack(side='left',padx=8)
        note=tk.Label(f);note.pack(pady=6)
        def selection(*_):
            result=choose(pool,grade.get(),key.get(),int(num.get()))
            note.config(text='可选 '+str(len(result))+' 题，含错题 '+str(sum(bool(d.get('wrong')) for n,d in result))+' 道')
            return result
        def reset(*_):
            key['values']=list(dict.fromkeys(t for n,d in pool if d['stage']==grade.get() for t in topiclist(d)+[d['topic']]))
            key.current(0);selection()
        def output():
            rows=[dict(d,_id=n) for n,d in selection()]
            folder=self.target()
            self.export(rows,folder/'专项','',key.get(),'pdf' if fmt.current() else 'docx');win.destroy();os.startfile(folder)
        grade.bind('<<ComboboxSelected>>',reset);num.bind('<<ComboboxSelected>>',selection);key.bind('<<ComboboxSelected>>',selection)
        reset();self.action(f,'生成训练卷',output,True,'right');self.center(win)

    def help(self):
        path=self.home/'使用说明.txt'
        if path.exists():os.startfile(path)
        else:messagebox.showinfo('题问','Ctrl + V 粘贴截图，Ctrl + S 保存。')
    def bind_paste(self,node):
        node.bindtags(('QuestionPaste',)+node.bindtags())
        for child in node.winfo_children():self.bind_paste(child)
    def clipimage(self):
        import time
        u=ctypes.windll.user32;kernel=ctypes.windll.kernel32
        u.GetClipboardData.restype=ctypes.c_void_p
        kernel.GlobalLock.argtypes=[ctypes.c_void_p];kernel.GlobalLock.restype=ctypes.c_void_p
        kernel.GlobalSize.argtypes=[ctypes.c_void_p];kernel.GlobalSize.restype=ctypes.c_size_t
        kernel.GlobalUnlock.argtypes=[ctypes.c_void_p]
        png=u.RegisterClipboardFormatW('PNG');mime=u.RegisterClipboardFormatW('image/png')
        if not any(u.IsClipboardFormatAvailable(x) for x in (png,mime,8,17,2,15)):return None
        for attempt in range(4):
            if attempt:time.sleep(.045)
            try:
                im=ImageGrab.grabclipboard()
                if isinstance(im,Image.Image):return im.convert('RGB')
                if isinstance(im,list) and len(im)==1 and Path(im[0]).suffix.lower() in ('.jpg','.jpeg','.webp','.bmp','.png'):
                    with Image.open(im[0]) as loaded:return ImageOps.exif_transpose(loaded).convert('RGB')
            except (OSError,ValueError,RuntimeError):pass
            if not u.OpenClipboard(None):continue
            try:
                for fmt in (png,mime,8,17):
                    if not u.IsClipboardFormatAvailable(fmt):continue
                    h=u.GetClipboardData(fmt)
                    if not h:continue
                    n=kernel.GlobalSize(h)
                    if not 0<n<150000000:continue
                    ptr=kernel.GlobalLock(h)
                    if not ptr:continue
                    try:b=ctypes.string_at(ptr,n)
                    finally:kernel.GlobalUnlock(h)
                    try:
                        with Image.open(io.BytesIO(b),formats=['PNG','DIB']) as loaded:return loaded.convert('RGB')
                    except (OSError,ValueError):pass
            finally:u.CloseClipboard()
    def paste(self,event=None):
        im=self.clipimage()
        if im is not None:
            if event is not None and event.widget is self.answer:
                self.import_answer(True)
                return 'break'
            self.new(im)
            return 'break'
        if event is None:messagebox.showinfo('粘贴截图','剪贴板里没有图片。请在 QQ 截图完成后，回到题问按 Ctrl + V。')
    def setbusy(self,value,msg):
        self.busy=value
        for b in (self.solve,self.similar,self.ai):b.config(state='disabled' if value else 'normal')
        self.msg.config(text=msg)
    def options(self):
        if provider['mode']=='离线扫描':return self.setup()
        if self.busy:return
        if not self.info()['body']:return messagebox.showinfo('相似题','请先输入题目或打开一道已保存的题。')
        win=tk.Toplevel(self.w);win.title('相似题');win.transient(self.w);win.grab_set();win.resizable(False,False)
        frame=tk.Frame(win,padx=22,pady=20);frame.pack()
        tk.Label(frame,text='按当前考点自编练习',font=('Microsoft YaHei UI',13,'bold')).pack(anchor='w')
        tk.Label(frame,text='生成后可预览，勾选的题目与原题归为一组。').pack(pady=8)
        line=tk.Frame(frame);line.pack(fill='x',pady=6)
        c=ttk.Combobox(line,values=['1 道','2 道','3 道','4 道','5 道'],width=7,state='readonly');c.current(2);c.pack(side='left')
        level=ttk.Combobox(line,values=['巩固基础','同等难度','提高难度','由易到难'],width=14,state='readonly');level.current(1);level.pack(side='right')
        tk.Label(frame,text='AI 会在线处理题干、考点和重绘数据。',fg='#4a666c').pack(pady=8)
        def start():
            n=c.current()+1;mode=level.get();win.destroy();self.assist(n,mode)
        self.action(frame,'生成相似题',start,True,'right')
        self.action(frame,'取消',win.destroy,False,'right')
        self.center(win)
    def center(self,win):
        win.update_idletasks()
        x=self.w.winfo_rootx()+(self.w.winfo_width()-win.winfo_width())//2
        y=self.w.winfo_rooty()+(self.w.winfo_height()-win.winfo_height())//2
        win.geometry('+'+str(max(0,x))+'+'+str(max(0,y)))
    def assist(self,count=0,level='同等难度'):
        if provider['mode']=='离线扫描':return self.setup()
        if self.busy:return
        d=self.info()
        if not d['body']:return messagebox.showinfo('AI 解答','请先识别或输入题干。')
        self.setbusy(True,'正在生成相似题和解析…' if count else '正在生成参考答案，完成后可编辑…')
        def finish(result,error):
            self.setbusy(False,'生成失败' if error else '生成完成，请核对题目条件和解答。')
            if error:return messagebox.showerror('题问',error)
            cur=self.info()
            if any(cur[k]!=d[k] for k in ('body','stage','topic','tags','draw')):
                return messagebox.showinfo('内容有变更','生成期间原题已修改，请针对新题重新生成。')
            if count:return self.preview(result)
            if cur['answer']:
                choice=messagebox.askyesnocancel('已有答案','选择“是”替换已有答案，“否”追加到末尾，或取消保留原答案。')
                if choice is None:return
                if choice:self.answer.delete('1.0','end')
                else:self.answer.insert('end','\n\n')
            self.answer.insert('end',result);self.answer.see('1.0');self.dirty=True
            self.msg.config(text='已填入 AI 参考答案，核对后按 Ctrl + S 保存。')
        def worker():
            try:result=tutor(d,count,level)
            except Exception as e:self.w.after(0,finish,None,str(e))
            else:self.w.after(0,finish,result,None)
        threading.Thread(target=worker,daemon=True).start()
    def preview(self,rows):
        win=tk.Toplevel(self.w);win.title('相似题预览');win.transient(self.w)
        win.geometry('%dx%d'%(min(870,self.w.winfo_width()-60),min(735,self.w.winfo_height()-70)))
        win.grab_set()
        tk.Label(win,text='勾选要保存的相似题，原题与所选题目将一起入库。',anchor='w',fg='#15494c',padx=16,pady=10).pack(fill='x')
        buttons=tk.Frame(win);buttons.pack(side='bottom',fill='x',padx=10,pady=8)
        frame=tk.Frame(win);frame.pack(fill='both',expand=True,padx=12)
        scroll=ttk.Scrollbar(frame);scroll.pack(side='right',fill='y')
        text=tk.Text(frame,wrap='char',font=('Times New Roman',13),padx=16,pady=10,spacing2=3,yscrollcommand=scroll.set,relief='flat')
        scroll.config(command=text.yview);text.pack(fill='both',expand=True);text.images=[]
        checks=[]
        for i,r in enumerate(rows,1):
            v=tk.BooleanVar(value=True);checks.append(v)
            text.window_create('end',window=tk.Checkbutton(text,text='第 '+str(i)+' 题   '+r['tags'],variable=v,bg='white',fg='#086457',font=('Microsoft YaHei UI',10,'bold')))
            text.insert('end','\n'+r['body']+'\n')
            if r['draw']:
                im=graph(r['draw']);im.thumbnail((360,210));text.images.append(ImageTk.PhotoImage(im));text.image_create('end',image=text.images[-1]);text.insert('end','\n')
            text.insert('end','参考答案  '+r['answer']+'\n\n')
        text.config(state='disabled')
        def accept():
            picks=[r for r,v in zip(rows,checks) if v.get()]
            if not picks:return messagebox.showinfo('相似题','请至少勾选一题。',parent=win)
            self.store_series(picks);win.destroy()
        self.action(buttons,'保存原题和所选题',accept,True,'right')
        self.action(buttons,'取消',win.destroy,False,'right')
        self.center(win)
    def store_series(self,items):
        cur=self.info()
        with self.db:
            ident=self.put(cur)
            group=self.group or ident
            for r in items:
                d=dict(r,group=group,source='AI 自编 · 原题 #'+str(ident))
                self.db.execute('insert into bank(info,photo) values(?,?)',(json.dumps(d,ensure_ascii=False),b''))
        self.current=ident;self.dirty=False;self.stage_filter.current(0);self.search.set('');self.only.set(True);self.refresh()
        self.msg.config(text='已新增 '+str(len(items))+' 道相似题，可在「导出 Word」中导出整组。')
    def export_group(self):
        group=self.group or self.current
        if not group:return messagebox.showinfo('题问','请先保存题目并添加相似题。')
        rows=[]
        for n,v in self.db.execute('select id,info from bank order by id'):
            d=json.loads(v)
            if (d.get('group') or n)==group:rows.append(self.info() if n==self.current else dict(d,_id=n))
        if len(rows)<2:return messagebox.showinfo('题问','此题尚未添加相似题。')
        path=self.target()
        self.export(rows,path/'相似题组.docx','专项练习 · '+rows[0]['topic']);os.startfile(path)
    def export(self,rows,path,title,focus='',fmt=None):
        out=[]
        for d in rows:
            if d.get('scan'):
                img=photo_for(self.db,d['_id'],d) if '_id' in d else clean(self.im,d['scan']-1,d['boxes'])
                d=dict(d,_image=img)
            out.append(d)
        return produce(out,path.parent,self.include.get(),fmt or ('pdf' if self.fmt.current() else 'docx'),focus)

    def rotate(self):
        if self.im and not self.busy:self.im=self.im.transpose(Image.Transpose.ROTATE_270);self.boxes=[[1-b,x,1-y,a] for x,y,a,b in self.boxes];self.figure=clean(self.im,self.scan-1,self.boxes) if self.scan else self.figure;self.switch('原图');self.dirty=True
    def switch(self,k):
        self.view=k
        for x,b in self.views.items():b.config(bg='#087768' if x==k else '#e5eeef',fg='white' if x==k else '#184351')
        self.paint()
    def paint(self):
        c=self.canvas;c.delete('all');w,h=c.winfo_width(),c.winfo_height()
        im=self.im if self.view=='原图' else self.figure
        if im is None:
            c.create_text(w/2,h/2,text='Ctrl + V  粘贴 QQ 截图\n\n点击 AI 识题开始整理' if self.view=='原图' else '本题没有重绘配图',justify='center',fill='#48716f',font=('Microsoft YaHei UI',12));return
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
        self.setbusy(True,'正在精读题图并重绘，请稍候…' if online else '正在离线识别…')
        def finish(d,error):
            self.setbusy(False,'识别未完成' if error else '已识别 · 校对后请保存')
            if error:return messagebox.showerror('识别失败',error)
            cur=self.info()
            if cur!=old and not messagebox.askyesno('题问','识别期间内容有修改，仍使用识别结果？'):return
            for k in ['title','exam','source','answer']:
                if cur[k]:d[k]=cur[k]
            if online:cur.update(scan=0,boxes=[])
            self.fill({**cur,**d});self.dirty=True
        def task():
            try:d=read_image(self.figure if not online and self.scan else self.im,online);self.w.after(0,finish,d,None)
            except Exception as e:self.w.after(0,finish,None,str(e))
        threading.Thread(target=task,daemon=True).start()
    def info(self):
        return dict(**{k:v.get().strip() for k,v in self.v.items()},body=self.body.get('1.0','end').strip(),answer=self.answer.get('1.0','end').strip(),warn=self.warn,draw=self.draw,group=self.group,wrong=self.wrong.get(),scan=self.scan,boxes=self.boxes)
    def save(self):
        if self.busy:return
        d=self.info()
        if not d['body'] and not d.get('scan'):return messagebox.showinfo('题问','请先录入题干或应用扫描净图。')
        with self.db:self.current=self.put(d)
        self.dirty=False
        if self.stage_filter.current()>0 and self.stage_filter.get()!=d['stage']:self.stage_filter.current(0)
        self.refresh()
        if not any(n==self.current for n,_ in self.rows):self.search.set('')
        self.msg.config(text='已保存  #'+str(self.current)+'   '+question_title(d)[:36])
    def put(self,d):
        buf=io.BytesIO()
        if self.im:self.im.save(buf,'PNG')
        cur=self.db.execute('insert or replace into bank values(?,?,?)',(self.current,json.dumps(d,ensure_ascii=False),buf.getvalue()))
        return cur.lastrowid
    def refresh(self):
        self.list.delete(*self.list.get_children());self.rows=[]
        group=getattr(self,'group',None) or self.current
        for n,v in self.db.execute('select id,info from bank order by id desc'):
            d=json.loads(v)
            if self.only.get() and (d.get('group') or n)!=group:continue
            if self.stage_filter.current()>0 and d['stage']!=self.stage_filter.get():continue
            if self.search.get().strip().lower() in (v+' '+question_title(d)).lower():
                item=(n,d)
                if self.only.get() and n==group:self.rows.insert(0,item)
                else:self.rows.append(item)
        for i,(n,d) in enumerate(self.rows):self.list.add_row(i,n,d,self.only.get())
        self.count.config(text='题库  '+str(len(self.rows)))
    def selection_note(self,e):
        sel=self.list.curselection()
        if len(sel)==1 and sel[0]<len(self.rows) and not self.busy:
            n,d=self.rows[sel[0]]
            self.msg.config(text='  ·  '.join(filter(None,['#'+str(n),question_title(d),d.get('exam')]))[:52])
    def openrow(self,e):
        if not self.list.curselection() or not self.ok():return
        self.current,d=self.rows[self.list.curselection()[0]];b=self.db.execute('select photo from bank where id=?',(self.current,)).fetchone()[0]
        self.im=Image.open(io.BytesIO(b)).copy() if b else None;self.fill(d);self.msg.config(text='编辑 #'+str(self.current)+'  '+question_title(d)[:36])
    def target(self):
        path=self.home/'复习资料';path.mkdir(exist_ok=True);return path
    def single(self):
        d=self.info()
        if not d['body'] and not d.get('scan'):return messagebox.showinfo('题问','请先录入题干或应用扫描净图。')
        path=self.target()
        f=path/'单题.docx';self.export([d],f,d['stage']+' · '+d['topic']);os.startfile(path)
    def batch(self,split):
        groups=defaultdict(list)
        for i in self.list.curselection():
            n,orig=self.rows[i];d=dict(orig,_id=n);groups[(d['stage'],d['topic']) if split else ()].append(d)
        if not groups:return messagebox.showinfo('题问','请先在左侧选择已保存的题目。')
        base=self.target()
        for k,rows in groups.items():
            path=base
            title=' · '.join(k)+'专项练习' if k else '数学综合练习'
            self.export(rows,path/(title+'.docx'),title)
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
            assert 'm:degHide' in Document(f)._element.xml
            app.store_series([app.info()]);assert len(app.rows)==2
            assert qr('http://127.0.0.1/').width>50
            assert (BASE/'mobile.html').exists()
            from papers import images,local_text
            answer_file=Path(tmp)/'answer.docx'
            word([dict(app.info(),draw=[])],answer_file,'自检')
            assert 'sqrt' in local_text(answer_file)
            test=Path(tmp)/'sample.pdf';Image.new('RGB',(600,500),'white').save(test,'PDF')
            assert len(list(images([test])))==1
            if '--pdf-test' in sys.argv:
                pdf([app.info()],Path(tmp)/'test.pdf','自检')
                assert (Path(tmp)/'test.pdf').read_bytes()[:4]==b'%PDF'
            app.db.close();w.destroy()
    else:
        app=Desk(w);w.state('zoomed');w.mainloop()
