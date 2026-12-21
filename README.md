<div align="center">

# 题问 · 数学备课室

把一张试卷里的错题，整理成下一次课的练习卷。

[![下载题问 v3.2 Windows 免安装便携版](docs/images/download.svg)](https://github.com/Shilohlar/TiWen/releases/download/v3.2/TiWen-v3.2-Windows-x64.zip)

**[直接下载 ZIP · Windows 64 位 · 30.7 MiB](https://github.com/Shilohlar/TiWen/releases/download/v3.2/TiWen-v3.2-Windows-x64.zip)** 　|　 [正式版发布页](https://github.com/Shilohlar/TiWen/releases/tag/v3.2)

[快速上手](#快速上手)　·　[全卷找错题](#全卷找错题)　·　[手机选题](#手机选题)　·　[完整使用说明](使用说明.txt)　·　[更新日志](CHANGELOG.md)

</div>

题问是一款面向小学、初中和高中数学教师的 Windows 桌面题库。把截图、照片或整份试卷导入电脑，按考试和知识点归档，优先抽取学生做错的题，导出可编辑的 Word 讲义或 PDF 练习卷。

![题问桌面主界面，左侧按标题浏览题库，中间查看重绘的直角三角形，右侧校对题干、考点与参考答案](docs/images/desktop.png)

## v3.3 本地测试版

上方公开下载仍为 v3.2。当前源码新增「AI 设置」，可选豆包、千问、DeepSeek 直连，也可使用免密钥的手动复制模式。具体步骤见 [使用说明](使用说明.txt)。直连需对应平台的开发者密钥，测试也可能计费。

## 快速上手

1. **解压运行。** 下载上方的 `TiWen-v3.2-Windows-x64.zip`，把整个压缩包解压到可写的文件夹。双击 **题问.exe**，保留同级的 `_internal` 文件夹。无需安装 Python。
2. **录入一道题。** 截图后在题问按 **Ctrl + V**，或点「导入 → 单题图片」。也能直接在题干框输入文字。没有 AI 时，点「扫描去手写」，对照原图调整去笔迹强度，框选残留笔迹，再点「应用净图」。
3. **保存到题库。** 选择学段和板块，填写考试名称、题目来源和知识点。需要复习的题勾选「错题」，按 **Ctrl + S** 保存。左侧双击标题可再次编辑。
4. **导出给学生。** 左侧按住 Ctrl 选择多道题，右下角选择 Word 或 PDF，取消「导出时附答案」，再点「导出 → 所选题目合成一卷」。用「导出 → 打开复习资料」查看文件。

> **升级已有题库**　退出旧版，备份 `题库.sqlite` 和 `复习资料`。把新版解压到空文件夹，首次启动前将备份复制到新版 `题问.exe` 旁。确认题目完整后再处理旧目录。

## 全卷找错题

选择「导入 → 全卷导入 · 自动找错题」，按页序添加一名学生的试卷照片或多页 PDF。有标准答案时可以一起导入。此功能需要支持图片输入的 AI。

程序先查看批改和扣分痕迹，再按题号对照参考答案。没有答案时，仅尝试复算作答清晰的客观题。下图的模拟卷有 4 道题，教师打叉的第 2 题和答案不符的第 3 题已勾选，空白的第 4 题留待核对。

![全卷核对窗口，模拟卷中 2 道错题、1 道待核对题和 1 道正确题](docs/images/paper-review.png)

点击题号查看作答、判断依据和原卷截图，点击第一列方框调整选择。请检查是否漏题、错判或裁切不全，再点「确认入库」。同一考试中已有的相同题干会跳过。

## 备课与组卷

| 要做的事 | 操作方法 |
| --- | --- |
| 导入自己的答案 | 在当前题的「导入答案」中选择截图、图片、PDF、TXT 或文字版 DOCX。预览后选择追加或替换，按 Ctrl + S 保存。 |
| 编辑公式与配图 | 题干中输入 `$\frac{1}{2}$`、`$\sqrt{x}$` 等公式，导出后可在 Word 中编辑。扫描图和重绘图保留为图片。 |
| 生成讲解和变式 | 「AI 解答」生成参考步骤。「相似题」按难度自编 1 至 5 道题，勾选后与原题成组保存。 |
| 按考点出卷 | 选择「导出 → 专项训练」，指定学段、考点和题量。先选错题，数量不足时只用同考点练习补齐。 |
| 分发学生卷和教师卷 | 先取消「导出时附答案」导出学生卷，再勾选并导出教师卷。同名文件自动编号。 |

## 手机选题

<table>
<tr>
<td width="36%" valign="top"><img src="docs/images/mobile.png" width="300" alt="手机端筛选初中数与式，按错题优先选中两道题，提供 Word 和 PDF 下载"></td>
<td valign="top">

**电脑和手机连接同一个可信 Wi-Fi，电脑保持运行。**

1. 在电脑点「手机连接 → 开启连接」，用手机相机扫码，选择系统浏览器打开。
2. 点「拍照录题」保存扫描题，或按学段、考试和知识点查找已有题目。
3. 勾选题目，也可以指定学段、考点和数量后点「错题优先组卷」。
4. 选择是否附答案，下载 Word 或 PDF 到手机。完成后关闭电脑上的连接窗口。

手机使用浏览器配套页面，无需安装手机应用。页面使用未加密的局域网 HTTP，持有链接的人可以查看题库、下载题卷和上传照片。请勿分享链接或二维码。连接窗口关闭或 30 分钟到期后，链接失效。

</td>
</tr>
</table>

## 使用条件与隐私

| 功能 | 需要什么 |
| --- | --- |
| 手工录题、离线扫描、题库检索、Word 组卷 | Windows 64 位便携版，无需 AI |
| 离线文字识别 | Windows 中文 OCR 语言包 |
| PDF 导出 | 电脑安装 Microsoft Edge 或 Google Chrome |
| AI 识题、全卷核对与图片答案转录 | 在「更多 → 换机与 AI 设置」配置已登录的 Codex 或支持图片输入的兼容模型 |
| AI 解答、相似题 | 已登录的 Codex 或兼容 Chat Completions 的模型服务 |

题库和资料保存在程序目录。使用 AI 时，所选图片、试卷、答案或题干等会发送给配置的服务，可能消耗额度。上传前请先遮挡姓名、考号等信息。离线扫描可能误删浅色印刷线，AI 也可能误读公式或手写内容，请对照原卷核实。本文截图均使用模拟数据。

## 从源码运行

<details>
<summary>展开 Windows 开发环境、测试和打包步骤</summary>

使用 Python 3.12（含 Tkinter），在项目根目录打开 PowerShell。

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe desk.py --self-test
.\.venv\Scripts\python.exe desk.py
~~~

关闭程序后，在同一目录打包。

~~~powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller==6.22.3
.\.venv\Scripts\Activate.ps1
.\build.ps1
~~~

将 `dist` 下的「题问」文件夹整体复制到可写位置。提交代码前请用 `git status` 检查，排除个人数据、密钥和备份。

</details>

[历史更新日志](CHANGELOG.md) · [所有版本标签](https://github.com/Shilohlar/TiWen/tags) · [问题反馈](https://github.com/Shilohlar/TiWen/issues)

反馈问题时，请注明 Windows 版本、题问版本与复现步骤，并先移除截图中的个人信息。
