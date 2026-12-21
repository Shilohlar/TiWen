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
        label('1　复制提问，粘贴到豆包、千问或 DeepSeek 的新对话。'+('再按顺序复制下方图片，逐张粘贴到同一条消息后发送。' if files else ''))
        prev=tk.Text(pane,height=4,width=62,wrap='char',padx=6,pady=5)
        prev.insert('1.0',request);prev.config(state='disabled');prev.pack(fill='x')
        row=tk.Frame(pane);row.pack(fill='x',pady=5)
        def copy():
            win.clipboard_clear();win.clipboard_append(request);status.config(text='提问已复制。请先粘贴到聊天框，再复制图片。')
        self.action(row,'复制提问',copy,True)
        def image(i):
            try:copy_picture(win,files[i])
            except OSError:return status.config(text='无法写入剪贴板，请重试或打开图片手动上传。')
            status.config(text=f'已复制第 {i+1} 张图，请粘贴到聊天框。')
        for i in range(len(files)):self.action(row,'复制图 '+str(i+1),lambda j=i:image(j))
        if files:self.action(row,'查看图片',lambda:os.startfile(files[0].parent),False,'right')
        label('2　请先去除姓名、考号等信息。把模型回复完整复制到下方，包含花括号。若格式有误，可请模型重新输出 JSON。')
        field=tk.Text(pane,height=9,width=62,wrap='char',padx=6,pady=6,undo=True);field.pack(fill='both',expand=True)
        status=tk.Label(pane,text='题问不会自动发送内容，也不读取聊天账号。',fg='#805124',anchor='w',justify='left',wraplength=585);status.pack(fill='x',pady=5)
        buttons=tk.Frame(pane);buttons.pack(fill='x')
        def cancel():
            win.destroy();event.set()
        def finish():
            s=field.get('1.0','end').strip()
            try:
                d=parsed(s)
                fieldname='items' if '"items":[' in request.split('题目数据：')[0] else ('body' if '试题录入与校对员' in request else 'answer')
                if not d.get(fieldname):raise ValueError('缺少 '+fieldname+' 内容，请重新复制完整回复。')
                if fieldname=='items' and (not isinstance(d['items'],list) or any(not isinstance(x,dict) for x in d['items'])):raise ValueError('题目列表格式不正确。')
            except ValueError as e:return status.config(text=str(e))
            answer.append(json.dumps(d,ensure_ascii=False));cancel()
        def paste():
            try:s=win.clipboard_get()
            except tk.TclError:return status.config(text='请先复制模型的文字回复。')
            field.delete('1.0','end');field.insert('1.0',s)
        self.action(buttons,'粘贴回复',paste);self.action(buttons,'导入回复',finish,True,'right');self.action(buttons,'取消',cancel,False,'right')
        win.protocol('WM_DELETE_WINDOW',cancel);self.center(win)
