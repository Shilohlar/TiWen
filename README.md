# 题问 2.0

加入 AI 参考答案、相似题、截图粘贴和根式排版修复。

本次归档补充了构建脚本和依赖列表。

**数据路径提醒**　此版本固定使用 E:\题问。请在隔离的测试环境中运行，避免误改现用题库。

Windows 64 位、Python 3.12（含 Tkinter）。在独立虚拟环境中运行以下命令。

~~~powershell
python -m pip install -r requirements.txt
python desk.py --self-test
python desk.py
~~~

如需构建桌面程序，在同一环境安装 pyinstaller==6.22.3 并执行 ./build.ps1。更多信息见 [使用说明](使用说明.txt)。
