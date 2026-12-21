from papers import *
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from PIL import ImageTk
import threading

PAPER=('试卷图片或 PDF','*.pdf *.png *.jpg *.jpeg *.bmp *.webp')
KEYS=('答案文件','*.txt *.docx *.pdf *.png *.jpg *.jpeg *.bmp *.webp')

class Imports:
    def background(self,func,done):
        self.setbusy(True,'正在导入，请稍候…')
        def progress(msg):self.w.after(0,self.msg.config,{'text':msg})
        def finish(value,err):
            self.setbusy(False,'请核对导入结果。' if not err else '未完成导入，原内容已保留。')
            if err:return messagebox.showerror('导入未完成',err)
            done(value)
        def work():
            try:value=func(progress)
            except Exception as e:self.w.after(0,finish,None,str(e))
            else:self.w.after(0,finish,value,None)
        threading.Thread(target=work,daemon=True).start()
    def import_answer(self,clip=False):
        if self.busy:return
        if clip:
            im=self.clipimage()
            if im is None:
                try:return self.show_answer(self.w.clipboard_get())
                except tk.TclError:return messagebox.showinfo('答案','请先复制文字或截图。')
            files=[im]
        else:
            files=filedialog.askopenfilenames(title='导入当前题的参考答案',filetypes=[KEYS])
            if not files:return
        if provider['mode'] not in ('离线扫描',MANUAL) and any(not isinstance(f,str) or Path(f).suffix.lower() not in ('.txt','.docx') for f in files):
            if not messagebox.askokcancel('答案识别','将把所选答案图像或 PDF 页面交给 '+provider['mode']+' 识别。请先遮挡个人信息。'):return
        self.background(lambda progress:answer_text(files,progress),self.show_answer)
    def show_answer(self,s):
        win=tk.Toplevel(self.w);win.transient(self.w);win.title('导入当前题答案');win.grab_set()
        tk.Label(win,text='请保留本题需要的答案与步骤，核对公式后再写入。',anchor='w').pack(padx=14,pady=10,fill='x')
        text=tk.Text(win,width=64,height=16,wrap='char',undo=True,padx=10,pady=10,font=('Times New Roman',13))
        text.pack(fill='both',expand=True,padx=12);text.insert('1.0',s)
        row=tk.Frame(win);row.pack(padx=10,pady=10,fill='x')
        def use(append):
            val=text.get('1.0','end').strip()
            if not val:return
            if append and self.answer.get('1.0','end').strip():val='\n\n'+val
            if not append:self.answer.delete('1.0','end')
            self.answer.insert('end',val);self.dirty=True;self.msg.config(text='已写入答案。请按 Ctrl + S 保存当前题。');win.destroy()
        self.action(row,'取消',win.destroy)
        has=bool(self.answer.get('1.0','end').strip())
        self.action(row,'追加到现有答案' if has else '填入答案',lambda:use(True),True,'right')
        if has:self.action(row,'替换原答案',lambda:use(False),False,'right')
        self.center(win)
    def import_exam(self):
        if self.busy:return
        if provider['mode']=='离线扫描':
            if messagebox.askyesno('需要视觉 AI','自动拆题与判断对错需要可读图片的 AI。是否打开设置？'):self.setup()
            return
        win=tk.Toplevel(self.w);win.title('全卷导入 · 自动找错题');win.transient(self.w);win.grab_set()
        f=tk.Frame(win,padx=18,pady=14);f.pack(fill='both',expand=True)
        tk.Label(f,text='导入一份学生试卷',font=('Microsoft YaHei UI',14,'bold')).pack(anchor='w')
        line=tk.Frame(f);line.pack(fill='x',pady=8)
        stage=ttk.Combobox(line,values=list(cats),state='readonly',width=8);stage.set(self.v['stage'].get());stage.pack(side='left')
        tk.Label(line,text='考试名称（可自动识别）').pack(side='left',padx=6)
        exam=ttk.Entry(line,width=27);exam.pack(side='left')
        def source(label,types):
            box=tk.LabelFrame(f,text=label,padx=6,pady=5);box.pack(fill='x',pady=5)
            lb=tk.Listbox(box,height=4,exportselection=False);lb.pack(side='left',fill='both',expand=True)
            actions=tk.Frame(box);actions.pack(side='right')
            paths=[]
            def add():
                files=filedialog.askopenfilenames(parent=win,filetypes=[types])
                for p in sorted(files,key=lambda x:re.sub(r'\d+',lambda m:m[0].zfill(12),Path(x).name)):
                    if p not in paths:paths.append(p);lb.insert('end',Path(p).name)
            def remove():
                if lb.curselection():
                    i=lb.curselection()[0];lb.delete(i);paths.pop(i)
            self.action(actions,'添加',add,side='top');self.action(actions,'移除',remove,side='top')
            return paths
        paths=source('① 试卷照片或 PDF，按页序添加',PAPER)
        keys=source('② 标准答案（可选）  ·  图片 / PDF / TXT / DOCX',KEYS)
        tip='每次导入一名学生的试卷。遮挡身份信息后，按提示分批复制图片和提问到聊天软件，\n再粘贴每批完整回复。图片较多时建议使用 API 直连。' if provider['mode']==MANUAL else '按批改痕迹和参考答案核对。无答案时仅复算可可靠判定的客观题。\n每次导入一名学生的试卷，先遮挡姓名和学号。确认后将发送所选文件的\n页面或文字给 '+provider['mode']+'，可能消耗额度。识别后先预览，不直接写入题库。'
        tk.Label(f,text=tip,justify='left',fg='#6f5028').pack(anchor='w',pady=8)
        def start():
            if not paths:return messagebox.showinfo('全卷导入','请先添加试卷。',parent=win)
            grade,name=stage.get(),exam.get().strip();win.destroy()
            self.background(lambda progress:analyze(paths,keys,grade,name,progress),self.review_exam)
        self.action(f,'识别并找错题',start,True,'right');self.action(f,'取消',win.destroy,False,'right')
        self.center(win)
    def review_exam(self,result):
        rows,errors=result
        win=tk.Toplevel(self.w);win.title('全卷核对 · 勾选要归为错题的项目');win.transient(self.w);win.grab_set()
        win.geometry('%dx%d'%(min(1160,self.w.winfo_screenwidth()-70),min(800,self.w.winfo_screenheight()-100)))
        foot=tk.Frame(win);foot.pack(side='bottom',fill='x',padx=10,pady=9)
        totals='　'.join(s+' '+str(sum(r['status']==s for r in rows)) for s in ['错题','待核对','正确'])
        head=tk.Frame(win);head.pack(fill='x',padx=10,pady=8)
        tk.Label(head,text=totals,font=('Microsoft YaHei UI',11,'bold'),fg='#006353').pack(side='left')
        tk.Label(head,text='考试名称').pack(side='left',padx=12)
        exam=ttk.Entry(head);exam.pack(side='left',fill='x',expand=True);exam.insert(0,rows[0]['info']['exam'])
        tk.Label(win,text='单击左栏方框或按空格调整错题。请对照原卷检查有无漏题，待核对题默认不入库。',anchor='w').pack(fill='x',padx=10)
        right=tk.Frame(win);right.pack(side='right',fill='both',expand=True,padx=10)
        left=tk.Frame(win);left.pack(side='left',fill='both',padx=10)
        tree=ttk.Treeview(left,columns=('check','num','status','title'),show='headings',selectmode='browse')
        for k,name,width in [('check','错题',49),('num','题号',62),('status','判断',73),('title','题目标题',170)]:
            tree.column(k,width=width,anchor='w');tree.heading(k,text=name)
        sb=ttk.Scrollbar(left,command=tree.yview);sb.pack(side='right',fill='y');tree.config(yscrollcommand=sb.set);tree.pack(fill='both',expand=True)
        tree.tag_configure('错题',foreground='#b3481b');tree.tag_configure('待核对',foreground='#99630c')
        tree.tag_configure('正确',foreground='#21635c')
        current=[None]
        note=tk.Label(right,wraplength=530,justify='left',anchor='w',fg='#73490f')
        note.pack(fill='x',pady=4)
        panel=tk.Frame(right);panel.pack(side='bottom',fill='x')
        fields={}
        for k,label in [('title','标题'),('tags','知识点')]:
            line=tk.Frame(panel);line.pack(fill='x',pady=2)
            tk.Label(line,text=label,width=7).pack(side='left');fields[k]=ttk.Entry(line);fields[k].pack(fill='x',expand=True)
        for k,label in [('body','题干（可校对）'),('answer','参考答案（无可靠答案时留空）')]:
            tk.Label(panel,text=label).pack(anchor='w')
            fields[k]=tk.Text(panel,width=35,height=4 if k=='body' else 3,wrap='char',undo=True)
            fields[k].pack(fill='x')
        picture=tk.Label(right,bg='white',cursor='hand2');picture.pack(fill='both',expand=True)
        count=tk.Label(foot);count.pack(side='left')
        def update(i):
            r=rows[i];v=('☑' if r['selected'] else '☐',r['no'],r['status'],question_title(r['info']))
            if tree.exists(str(i)):tree.item(str(i),values=v)
            else:tree.insert('','end',iid=str(i),values=v,tags=(r['status'],))
            count.config(text='已选错题 '+str(sum(t['selected'] for t in rows))+' 道')
        def flush():
            i=current[0]
            if i is None:return
            for k,a in fields.items():rows[i]['info'][k]=(a.get('1.0','end') if isinstance(a,tk.Text) else a.get()).strip()
            update(i)
        def show(*args):
            if not tree.selection():return
            i=int(tree.selection()[0])
            if current[0]==i:return
            flush();current[0]=i;r=rows[i];d=r['info']
            note.config(text=('学生作答：'+(d['student'] or '未能确认')[:65]+'\n判断依据：'+d['warn'][:130]).replace('$',''))
            for k,a in fields.items():
                start='1.0' if isinstance(a,tk.Text) else 0
                a.delete(start,'end');a.insert(start,d[k])
                if isinstance(a,tk.Text):a.edit_reset()
            im=Image.open(io.BytesIO(r['photo']));im.thumbnail((605,246))
            picture.img=ImageTk.PhotoImage(im);picture.config(image=picture.img)
        def enlarge(e):
            w=tk.Toplevel(win);w.title('原卷截图');im=Image.open(io.BytesIO(rows[current[0]]['photo']))
            im.thumbnail((w.winfo_screenwidth()-100,w.winfo_screenheight()-160));w.pic=ImageTk.PhotoImage(im)
            tk.Label(w,image=w.pic).pack()
        picture.bind('<Button-1>',enlarge)
        def toggle(e):
            if e.keysym=='space':i=tree.focus()
            elif tree.identify_column(e.x)=='#1':i=tree.identify_row(e.y)
            else:return
            if i:
                tree.selection_set(i);tree.focus(i);n=int(i);rows[n]['selected']=not rows[n]['selected'];update(n)
                return 'break'
        tree.bind('<Button-1>',toggle);tree.bind('<space>',toggle)
        tree.bind('<<TreeviewSelect>>',show)
        for i in range(len(rows)):update(i)
        tree.selection_set('0');tree.focus('0');show()
        keep=tk.BooleanVar(value=False)
        tk.Checkbutton(foot,text='同时收录正确题为普通练习',variable=keep).pack(side='left',padx=8)
        def save():
            flush();chosen=[r for r in rows if r['selected'] or (keep.get() and r['status']=='正确')]
            if not chosen:return messagebox.showinfo('确认','请先勾选要保留的题目。',parent=win)
            for r in chosen:
                if not r['info']['body']:return messagebox.showerror('请补充题干','第'+r['no']+'题缺少题干，请补充或取消勾选。',parent=win)
            stored,skipped=self.write_paper(chosen,exam.get().strip())
            win.destroy();self.only.set(False);self.stage_filter.current(0);self.search.set('');self.refresh()
            self.msg.config(text=f'全卷导入完成 · 新增 {stored} 题，跳过重复 {skipped} 题')
        self.action(foot,'确认入库',save,True,'right');self.action(foot,'取消',win.destroy,False,'right')
        self.center(win)
        if errors:messagebox.showwarning('部分页面未完成','\n'.join(errors)[:900],parent=win)
    def write_paper(self,rows,exam):
        def key(d):return (d.get('exam',''),re.sub(r'\s+','',d['body']))
        seen={key(json.loads(v)) for v, in self.db.execute('select info from bank')}
        added=0
        with self.db:
            for r in rows:
                d=dict(r['info'],exam=exam,wrong=bool(r['selected']))
                if key(d) in seen:continue
                self.db.execute('insert into bank(info,photo) values(?,?)',(json.dumps(d,ensure_ascii=False),r['photo']))
                added+=1;seen.add(key(d))
        return added,len(rows)-added
