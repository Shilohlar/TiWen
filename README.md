# 题问 3.0

支持手机连接、离线扫描、PDF 导出和错题优先组卷。

本次归档补充了构建脚本和依赖列表。

Windows 64 位、Python 3.12（含 Tkinter）。在独立虚拟环境中运行以下命令。

~~~powershell
python -m pip install -r requirements.txt
python desk.py --self-test
python desk.py
~~~

如需构建桌面程序，在同一环境安装 pyinstaller==6.22.3 并执行 ./build.ps1。更多信息见 [使用说明](使用说明.txt)。
