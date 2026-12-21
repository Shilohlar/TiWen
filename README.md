# 题问 1.0

初版桌面程序，支持识题、绘图和 Word 公式导出。

本次归档补充了构建脚本和依赖列表。原版未标版本号，归档时标为 1.0。engine.py 根据升级脚本还原，已逐项比对原程序编译模块的字节码与常量。

**数据路径提醒**　此版本固定使用 E:\题问。请在隔离的测试环境中运行，避免误改现用题库。

Windows 64 位、Python 3.12（含 Tkinter）。在独立虚拟环境中运行以下命令。

~~~powershell
python -m pip install -r requirements.txt
python desk.py --self-test
python desk.py
~~~

如需构建桌面程序，在同一环境安装 pyinstaller==6.22.3 并执行 ./build.ps1。更多信息见 [使用说明](使用说明.txt)。
