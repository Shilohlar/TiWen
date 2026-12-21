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

## 历史版本

点击版本名查看当时的源码和使用说明。提交时间为补录时间，版本顺序以标签为准。

| 版本 | 主要功能 |
| --- | --- |
| [题问 3.2](https://github.com/Shilohlar/TiWen/tree/v3.2) | 全卷找错题、答案导入和导出文件整理 |
| [题问 3.1](https://github.com/Shilohlar/TiWen/tree/v3.1) | 题目标题、小学数学和学段筛选 |
| [题问 3.0](https://github.com/Shilohlar/TiWen/tree/v3.0) | 手机连接、离线扫描、PDF 导出和错题优先组卷 |
| [题问 2.0](https://github.com/Shilohlar/TiWen/tree/v2.0) | 截图粘贴、参考答案和相似题组 |
| [题问 1.0](https://github.com/Shilohlar/TiWen/tree/v1.0) | Windows 桌面版、AI 识题、图形重绘和可编辑公式 |
| [拾题网页版](https://github.com/Shilohlar/TiWen/tree/web-prototype) | 照片录入、离线识别、分类和 Word 导出 |

最早的网页原型标记为 web-prototype，首个桌面版补记为 v1.0。1.0 的 engine.py 根据升级脚本还原，并与归档程序中的编译模块核对。历史版本的依赖清单、构建脚本和 README 在归档时补齐。请在独立环境中试用旧版，1.0 和 2.0 会读写 E:\题问 下的数据库。
