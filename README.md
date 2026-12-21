# 题问 3.2

面向小学、初中和高中数学辅导的 Windows 桌面题库。支持截图录题、离线扫描、AI 识题和全卷错题核对、答案导入、相似题组卷、局域网手机访问及 Word、PDF 导出。

## 从源码运行

使用 Windows 64 位、Python 3.12（含 Tkinter）。在项目根目录打开 PowerShell。

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe desk.py
~~~

离线扫描不需要 AI。离线文字识别依赖 Windows 中文 OCR。使用 AI 时可配置已登录的 Codex 或支持 Chat Completions 的接口。图片识别需要视觉模型。PDF 导出需要 Edge 或 Chrome。

## 测试和打包

~~~powershell
.\.venv\Scripts\python.exe desk.py --self-test
.\.venv\Scripts\python.exe -m pip install pyinstaller==6.22.3
.\.venv\Scripts\Activate.ps1
.\build.ps1
~~~

将生成的 dist 下的题问目录整体复制到可写位置运行。详细操作见 [使用说明](使用说明.txt)。

## 隐私

本地数据库可能包含学生照片、考试信息及作答记录。提交前检查 git status，避免将个人数据、密钥和备份加入版本库。AI 功能会把所选内容发送给配置的模型服务，请先遮挡身份信息。手机连接只应在可信私人网络上开启，局域网 HTTP 未加密。
