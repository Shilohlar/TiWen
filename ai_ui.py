from ai_services import *
import tkinter as tk
from tkinter import ttk,messagebox
import threading,ctypes

def copy_picture(win,path):
    with Image.open(path) as im:
        buf=io.BytesIO();im.convert('RGB').save(buf,'BMP')
    data=buf.getvalue()[14:]
    k=ctypes.windll.kernel32;u=ctypes.windll.user32;ptr=ctypes.c_void_p
    k.GlobalAlloc.argtypes=[ctypes.c_uint,ctypes.c_size_t];k.GlobalAlloc.restype=ptr
    k.GlobalLock.argtypes=[ptr];k.GlobalLock.restype=ptr
    k.GlobalUnlock.argtypes=[ptr];k.GlobalFree.argtypes=[ptr];k.GlobalFree.restype=ptr
    u.OpenClipboard.argtypes=[ptr];u.SetClipboardData.argtypes=[ctypes.c_uint,ptr];u.SetClipboardData.restype=ptr
    handle=k.GlobalAlloc(2,len(data))
    if not handle:raise OSError()
    try:
        mem=k.GlobalLock(handle)
        if not mem:raise OSError()
        ctypes.memmove(mem,data,len(data));k.GlobalUnlock(handle)
        if not u.OpenClipboard(win.winfo_id()):raise OSError()
        try:
            if not u.EmptyClipboard() or not u.SetClipboardData(8,handle):raise OSError()
            handle=None
        finally:u.CloseClipboard()
    finally:
        if handle:k.GlobalFree(handle)

class AISettings:
    def open_guide(self):
        for p in [self.home/'题问新手图解.pdf',Path(__file__).resolve().parent/'题问新手图解.pdf']:
            if p.is_file():os.startfile(p);return
        self.help()
    def welcome(self):
        if self.busy:return
        win=tk.Toplevel(self.w);win.title('题问 · 新手入门');win.transient(self.w);win.grab_set()
        win.configure(bg='white')
        top=tk.Frame(win,bg='#10383d',padx=22,pady=16);top.pack(fill='x')
        def line(parent,text,size=10,bold=False,fg='#315059'):
            obj=tk.Label(parent,text=text,font=('Microsoft YaHei UI',size,'bold' if bold else 'normal'),fg=fg,bg=parent['bg'],anchor='w',justify='left',wraplength=500)
            obj.pack(fill='x',pady=3);return obj
        line(top,'第一次用题问？',16,True,'white')
        line(top,'会用聊天软件，就能整理第一道题。',10,False,'#d1f3ea')
        area=tk.Frame(win,bg='white',padx=22,pady=12);area.pack(fill='x')
        def select(name):
            vals=dict(mode=name,url='',model='',key='')
            if provider.get('key') and not messagebox.askyesno('切换方式','切换后需重新输入原服务的密钥。继续吗？',parent=win):return
            apply_cfg(vals,self.home/'偏好.json')
            self.mode();win.destroy()
            self.msg.config(text='按 Ctrl + V 粘贴截图，再点「AI 识题」。' if name==MANUAL else '导入图片后点「扫描去手写」，可直接保存净图。')
        line(area,'我有豆包、千问或 DeepSeek 账号',12,True,'#006859')
        line(area,'用自己的聊天账号，复制提问和图片，再把回复粘回题问。\n不用申请密钥，题问不会自动发送资料。')
        actions=tk.Frame(area,bg='white');actions.pack(fill='x',pady=5)
        self.action(actions,'用聊天助手（免密钥）',lambda:select(MANUAL),True)
        self.action(actions,'先练习一次',lambda:self.practice(win))
        ttk.Separator(area).pack(fill='x',pady=9)
        line(area,'我只想扫描和组卷',11,True)
        line(area,'不用注册，图片留在电脑里。可淡化笔迹、标错题、导出 Word。')
        row=tk.Frame(area,bg='white');row.pack(fill='x')
        self.action(row,'使用离线扫描',lambda:select('离线扫描'))
        ttk.Separator(area).pack(fill='x',pady=9)
        line(area,'想让题问自动识题？已有开发平台密钥或 Codex 时再配置。')
        foot=tk.Frame(area,bg='white');foot.pack(fill='x',pady=5)
        self.action(foot,'自动识题设置',lambda:(win.destroy(),self.setup()))
        self.action(foot,'打开图文教程',self.open_guide)
        self.action(foot,'关闭',win.destroy,False,'right')
        self.center(win)
    def practice(self,parent):
        win=tk.Toplevel(parent);win.title('题问 · 跟着做一次');win.transient(parent);win.grab_set()
        stage=tk.Frame(win,padx=22,pady=16,bg='white');stage.pack(fill='both',expand=True)
        def line(text,size=10,color='#164647'):
            o=tk.Label(stage,text=text,bg='white',fg=color,anchor='w',justify='left',font=('Microsoft YaHei UI',size),wraplength=470)
            o.pack(fill='x',pady=5);return o
        line('模拟练习   /   不联网，不改变剪贴板，不写入题库',10,'#657779')
        title=line('',14);body=line('')
        sample=tk.Label(stage,width=38,height=4,bg='#eef7f5',fg='#084c49',font=('Microsoft YaHei UI',12),wraplength=430,justify='left')
        sample.pack(fill='x',pady=10)
        row=tk.Frame(stage,bg='white');row.pack(fill='x')
        steps=[
            ('1 / 4　先复制提问','假设你已在题问中导入一道题，点了「AI 识题」。现在点下方按钮，试试第一步。','示例题图　　计算 37 + 25。','复制提问'),
            ('2 / 4　再复制图片','实际操作时，先去聊天框按 Ctrl + V 粘贴提问，暂时别发送。再回题问复制图片。','模拟聊天框\\n请识别这道数学题，整理题干和知识点。','复制图 1'),
            ('3 / 4　复制完整回复','把图也粘贴到同一条消息里，看到图片后发送。等 AI 回答完，点回答旁的复制按钮，回来粘贴。','模拟回复\\n{"body":"计算 37 + 25。","tags":"两位数加法"}','粘贴回复'),
            ('4 / 4　把回复导入题问','即使回复里有很多符号，也不用自己改。导入后检查题干、学段和知识点。','模拟导入预览\\n小学　·　两位数加法\\n计算 37 + 25。','导入回复'),
            ('练习完成','正式录题时，核对无误后按 Ctrl + S 保存。关闭这里，在新手入门中选择「用聊天助手（免密钥）」。','练习不会保存，也没有发送任何内容。','完成')]
        def close():
            win.destroy();parent.grab_set()
        def switch(i):
            if i==len(steps):close();return
            h,t,s,b=steps[i];title.config(text=h);body.config(text=t);sample.config(text=s.replace('\\n','\n'))
            nxt.config(text=b,command=lambda:switch(i+1));self.center(win)
        nxt=self.action(row,'',lambda:None,True,'right');self.action(row,'退出练习',close)
        win.protocol('WM_DELETE_WINDOW',close);switch(0)


    def setup(self):
        if self.busy:return
        win=tk.Toplevel(self.w);win.title('题问 · AI 设置');win.transient(self.w);win.grab_set()
        panel=tk.Frame(win,padx=22,pady=15);panel.pack()
        def note(txt='',color='#405d63'):
            l=tk.Label(panel,text=txt,fg=color,anchor='w',justify='left',wraplength=520)
            l.pack(fill='x',pady=5);return l
        note('选择使用方式','#006859').configure(font=('Microsoft YaHei UI',14,'bold'))
        note('只有豆包、千问或 DeepSeek 聊天账号？选「聊天助手（免密钥）」。\n已有开发平台 API Key？直接选择相应服务商。')
        mode=tk.StringVar(value=provider['mode'])
        box=ttk.Combobox(panel,textvariable=mode,values=MODES,width=50,state='readonly');box.pack(fill='x',pady=5)
        helptext=note()
        fields=tk.Frame(panel);fields.pack(fill='x')
        text={};entries={}
        for i,(k,label) in enumerate([('url','接口地址'),('model','模型 / 接入点'),('key','API Key')]):
            v=text[k]=tk.StringVar()
            tk.Label(fields,text=label,anchor='w').grid(row=i,column=0,sticky='w',padx=(0,10),pady=5)
            entries[k]=ttk.Entry(fields,textvariable=v,show='•' if k=='key' else '',width=43)
            entries[k].grid(row=i,column=1,sticky='ew')
        fields.columnconfigure(1,weight=1)
        privacy=note()
        actions=tk.Frame(panel);actions.pack(fill='x',pady=4)
        feedback=note('','#006859')
        bottom=tk.Frame(panel);bottom.pack(fill='x')
        running=[False]
        def cfg():return dict(mode=mode.get(),**{k:v.get().strip() for k,v in text.items()})
        def close():
            if not running[0]:win.destroy()
        def accept():
            vals=cfg()
            try:check_cfg(vals)
            except ValueError as e:return messagebox.showinfo('设置',str(e),parent=win)
            if mode.get() in API_MODES:
                if not messagebox.askokcancel('确认接口','启用后，AI 操作将把所选内容交给以下服务，可能产生费用。\n'+vals['url']+'\n同意使用该接口？',parent=win):return
            apply_cfg(vals,self.home/'偏好.json');self.mode();win.destroy()
        def test(image):
            if running[0]:return
            options=cfg()
            try:check_cfg(options)
            except ValueError as e:return feedback.config(text=str(e),fg='#923021')
            if options['mode']==CUSTOM and not messagebox.askokcancel('测试接口','即将向 '+options['url']+' 发送测试请求及所填密钥，请核对地址。',parent=win):return
            def busy(flag):
                running[0]=flag
                for b in (save,cancel,txt,img):b.config(state='disabled' if flag else 'normal')
                box.config(state='disabled' if flag else 'readonly')
                for k,e in entries.items():e.config(state='disabled' if flag else ('readonly' if k=='url' and options['mode'] in PRESETS else 'normal'))
            busy(True);feedback.config(text='正在测试，请稍候…',fg='#006859')
            def end(msg,ok):
                busy(False);feedback.config(text=msg,fg='#006859' if ok else '#923021')
            def task():
                try:result=test_service(options,image)
                except Exception as e:self.w.after(0,end,str(e),False)
                else:self.w.after(0,end,result,True)
            threading.Thread(target=task,daemon=True).start()
        def console():
            if mode.get() in PRESETS:os.startfile(PRESETS[mode.get()][2])
            elif mode.get()=='Codex':os.startfile('https://chatgpt.com/codex')
        link=self.action(actions,'获取密钥',console)
        txt=self.action(actions,'测试文字',lambda:test(False))
        img=self.action(actions,'测试识图',lambda:test(True))
        save=self.action(bottom,'应用设置',accept,True,'right')
        cancel=self.action(bottom,'取消',close,False,'right')
        self.action(bottom,'图文教程',self.open_guide)
        win.protocol('WM_DELETE_WINDOW',close)
        def update(*args):
            name=mode.get();feedback.config(text='')
            for b in (link,txt,img):b.pack_forget()
            if name in API_MODES:
                fields.pack(before=privacy,fill='x')
                tpl=PRESETS.get(name,('http://127.0.0.1:11434/v1','','','使用支持 Chat Completions 的服务，图片输入还需视觉模型。'))
                helptext.config(text=tpl[3])
                text['url'].set(provider['url'] if name==CUSTOM and name==provider['mode'] else tpl[0])
                text['model'].set(provider['model'] if name==provider['mode'] and provider['model'] else tpl[1])
                text['key'].set(provider['key'] if name==provider['mode'] else '')
                entries['url'].config(state='readonly' if name in PRESETS else 'normal')
                privacy.config(text='密钥只在本次运行有效。下次启动请重新填写。测试只发送内置算式或随机数字图片，可能按服务商规则计费。请先遮挡学生身份信息。')
                for b in ([link,txt,img] if name in PRESETS else [txt,img]):b.pack(side='left',padx=3)
                link.config(text='获取密钥')
            else:
                fields.pack_forget()
                for v in text.values():v.set('')
                helptext.config(text={MANUAL:'在题问点「AI 识题」「AI 解答」或「相似题」，按提示把提问和图片复制到聊天软件。把完整回复粘回题问，即可校对入库。','离线扫描':'在电脑上淡化彩笔、框选擦除、管理题库和导出资料，无需账号。文字识别依赖 Windows 中文 OCR。','Codex':'需要本机已安装且登录 Codex。使用 AI 时通过 Codex 处理题目。'}[name])
                privacy.config(text={MANUAL:'题问不会自动上传。请使用支持图片和结构化回复的聊天模型，发送前遮挡个人信息。','离线扫描':'离线模式无需密钥。要使用自动识题或生成答案，可随时切换。','Codex':'只有点击识题、解答、出题或试卷分析时才会发送所选内容。'}[name])
                if name=='Codex':link.config(text='打开 Codex 官网');link.pack(side='left')
            self.center(win)
        box.bind('<<ComboboxSelected>>',update);update()

    def relay(self,request,files):
        event=threading.Event();answer=[]
        def present():
            try:self.relay_window(request,files,event,answer)
            except Exception as e:
                answer.append(e);event.set()
        self.w.after(0,present);event.wait()
        if not answer:raise Cancelled('已取消，未写入本次结果。')
        if isinstance(answer[0],Exception):raise answer[0]
        return answer[0]

    def relay_window(self,request,files,event,answer):
        win=tk.Toplevel(self.w);win.title('聊天助手 · 手动导入');win.transient(self.w);win.grab_set()
        pane=tk.Frame(win,padx=18,pady=12);pane.pack(fill='both',expand=True)
        def label(s):
            tk.Label(pane,text=s,anchor='w',justify='left',wraplength=590,fg='#133f42').pack(fill='x',pady=5)
        def title(text):
            tk.Label(pane,text=text,font=('Microsoft YaHei UI',12,'bold'),fg='#086457',anchor='w').pack(fill='x',pady=(7,2))
        title('1　打开常用的聊天软件，新建对话')
        label('已打开聊天软件可直接跳到第 2 步。下方按钮只打开官网，不会发送内容。')
        sites=tk.Frame(pane);sites.pack(fill='x')
        for name,url in [('豆包','https://www.doubao.com/chat/'),('千问','https://www.qianwen.com/chat/'),('DeepSeek','https://chat.deepseek.com/')]:
            self.action(sites,name,lambda u=url:os.startfile(u))
        self.action(sites,'图文教程',self.open_guide,False,'right')
        title('2　把提问'+('和图片' if files else '')+'发到聊天框')
        label('点「复制提问」，在聊天框按 Ctrl+V。'+('先别发送！回题问逐张复制图片，粘贴到同一条消息后再发送。' if files else '粘贴后发送即可。')+'请先遮挡姓名和考号。')
        row=tk.Frame(pane);row.pack(fill='x',pady=4)
        def copy():
            win.clipboard_clear();win.clipboard_append(request);status.config(text='提问已复制。请先去聊天框按 Ctrl + V 粘贴。')
        self.action(row,'复制提问',copy,True)
        def image(i):
            try:copy_picture(win,files[i])
            except OSError:return status.config(text='剪贴板暂不可用。点「查看图片」，将图片拖到聊天框。')
            status.config(text=f'已复制第 {i+1} 张图，请粘贴到聊天框。')
        for i in range(len(files)):self.action(row,'复制图 '+str(i+1),lambda j=i:image(j))
        if files:self.action(row,'查看图片',lambda:os.startfile(files[0].parent),False,'right')
        def view():
            dlg=tk.Toplevel(win);dlg.title('查看将要复制的提问');dlg.transient(win);dlg.grab_set()
            text=tk.Text(dlg,height=18,width=68,wrap='char',padx=10,pady=10)
            text.insert('1.0',request);text.config(state='disabled');text.pack(fill='both',expand=True)
            def close():dlg.destroy();win.grab_set()
            dlg.protocol('WM_DELETE_WINDOW',close)
            self.action(dlg,'关闭',close,False,'right');self.center(dlg)
        self.action(row,'查看提问',view,False,'right')
        title('3　复制完整回答，回到题问')
        label('等回答结束，点回答旁的「复制」。回来点「粘贴回复」，再点「导入回复」。符号不用手动修改。')
        field=tk.Text(pane,height=6,width=60,wrap='char',padx=6,pady=6,undo=True);field.pack(fill='both',expand=True)
        status=tk.Label(pane,text='如果回复格式不对，点「复制纠正提示」，发到原对话后再试。',fg='#805124',anchor='w',justify='left',wraplength=545);status.pack(fill='x',pady=5)
        buttons=tk.Frame(pane);buttons.pack(fill='x')
        def retry():
            win.clipboard_clear();win.clipboard_append('请把刚才的回答按我最初给出的全部字段重新整理为严格合法的 JSON，放在一个 json 代码块内，字段名和字符串使用英文双引号，数学公式反斜杠双写。不要省略题干，不要在代码块外写任何内容。')
            status.config(text='已复制纠正提示。请发到刚才的聊天对话里，然后复制新回答。')
        self.action(buttons,'复制纠正提示',retry)

        def cancel():
            win.destroy();event.set()
        def finish():
            s=field.get('1.0','end').strip()
            try:
                d=parsed(s)
                fieldname='items' if '"items":[' in request.split('题目数据：')[0] else ('body' if '试题录入与校对员' in request else 'answer')
                if not d.get(fieldname):raise ValueError('缺少 '+fieldname+' 内容，请重新复制完整回复。')
                if fieldname=='items' and (not isinstance(d['items'],list) or any(not isinstance(x,dict) for x in d['items'])):raise ValueError('题目列表格式不正确。')
            except ValueError as e:return status.config(text='请点「复制纠正提示」，发回原对话，再复制完整的新回复。' if 'JSON' in str(e) or '缺少' in str(e) else str(e))
            answer.append(json.dumps(d,ensure_ascii=False));cancel()
        def paste():
            try:s=win.clipboard_get()
            except tk.TclError:return status.config(text='请先复制模型的文字回复。')
            field.delete('1.0','end');field.insert('1.0',s)
        self.action(buttons,'粘贴回复',paste);self.action(buttons,'导入回复',finish,True,'right');self.action(buttons,'取消',cancel,False,'right')
        win.protocol('WM_DELETE_WINDOW',cancel);self.center(win)
