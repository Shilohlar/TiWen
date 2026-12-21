# 题问更新日志与历史下载

**[下载最新版 v3.3.1 · Windows 64 位 ZIP](https://github.com/Shilohlar/TiWen/releases/download/v3.3.1/TiWen-v3.3.1-Windows-x64.zip)**　·　[新手图解](题问新手图解.pdf)　·　[返回首页](README.md)

桌面版均需完整解压，保留 `_internal` 文件夹。升级前请备份 `题库.sqlite` 和 `复习资料`。试用旧版时，请另建目录，不要覆盖新版或直接使用新版题库。

## v3.3.1 · 免密钥聊天助手与新手引导

**[下载 v3.3.1 · Windows 64 位 ZIP](https://github.com/Shilohlar/TiWen/releases/download/v3.3.1/TiWen-v3.3.1-Windows-x64.zip)**　·　[发布页](https://github.com/Shilohlar/TiWen/releases/tag/v3.3.1)　·　[源码 ZIP](https://github.com/Shilohlar/TiWen/archive/refs/tags/v3.3.1.zip)

- 新增「新手入门」、四步模拟练习和[图文教程](题问新手图解.pdf)。练习不联网，也不写入题库。
- 聊天助手分步引导复制提问和图片。回复格式有误时，可复制纠正提示，发回原对话。

## v3.3 · 豆包、千问与 DeepSeek

**[下载 v3.3 · Windows 64 位 ZIP](https://github.com/Shilohlar/TiWen/releases/download/v3.3/TiWen-v3.3-Windows-x64.zip)**　·　[发布页](https://github.com/Shilohlar/TiWen/releases/tag/v3.3)　·　[源码 ZIP](https://github.com/Shilohlar/TiWen/archive/refs/tags/v3.3.zip)

- 新增豆包（火山方舟）、千问（阿里云百炼）和 DeepSeek 的 API 预设。可以用内置算式和随机图片分别检测文字和识图能力。密钥只在本次运行中使用。
- 新增聊天助手。没有 API Key 时，可手动复制提问和图片，粘贴模型返回的 JSON，校对后入库。
- 保留离线扫描、Codex 和自定义接口。配置方法见 [使用说明](使用说明.txt)。

## v3.2 · 全卷核对与答案导入

**[下载 v3.2 · Windows 64 位 ZIP](https://github.com/Shilohlar/TiWen/releases/download/v3.2/TiWen-v3.2-Windows-x64.zip)**　·　[发布页](https://github.com/Shilohlar/TiWen/releases/tag/v3.2)　·　[源码 ZIP](https://github.com/Shilohlar/TiWen/archive/refs/tags/v3.2.zip)

- 按页导入一名学生的试卷照片或 PDF，可附标准答案。预览中显示原题截图、学生作答、判断依据和参考答案。
- 区分错题、正确题和待核对题。可调整勾选、修改题干和答案，再批量入库。相同考试中的重复题干会跳过。
- 当前题支持从剪贴板、图片、PDF、TXT 或文字版 DOCX 导入答案，允许追加或替换。
- 电脑导出的文件统一保存在“复习资料”第一层，同名自动编号。

## v3.1 · 标题与小学数学

**[下载 v3.1 · Windows 64 位 ZIP](https://github.com/Shilohlar/TiWen/releases/download/v3.1/TiWen-v3.1-Windows-x64.zip)**　·　[发布页](https://github.com/Shilohlar/TiWen/releases/tag/v3.1)　·　[源码 ZIP](https://github.com/Shilohlar/TiWen/archive/refs/tags/v3.1.zip)

- 左侧题库按两行展示题目标题、学段、板块和题号。旧题可根据已有考点生成标题，用户可编辑或搜索。
- 新增小学数学 14 个板块，覆盖数与运算、图形、统计和解决问题等内容。电脑和手机均支持按学段选题。

## v3.0 · 手机选题与错题优先

**[下载 v3.0 · Windows 64 位 ZIP](https://github.com/Shilohlar/TiWen/releases/download/v3.0/TiWen-v3.0-Windows-x64.zip)**　·　[发布页](https://github.com/Shilohlar/TiWen/releases/tag/v3.0)　·　[源码 ZIP](https://github.com/Shilohlar/TiWen/archive/refs/tags/v3.0.zip)

- 支持手机扫码连接电脑，在同一局域网内拍照、浏览、勾选题目和下载练习卷。
- 新增离线扫描、框选擦除和兼容模型接口设置。
- 专项训练按学段和考点优先使用错题，可选 Word 或 PDF，支持隐藏答案。
- 导出标题加入日期、考试和考点。题库改为随程序目录保存，方便迁移。

## v2.0 · 参考答案与相似题

**旧版提醒**　该程序固定读写 `E:\题问`，请在有 E 盘的独立测试环境中运行，避免改动现有题库。

**[下载 v2.0 · Windows 64 位 ZIP](https://github.com/Shilohlar/TiWen/releases/download/v2.0/TiWen-v2.0-Windows-x64.zip)**　·　[发布页](https://github.com/Shilohlar/TiWen/releases/tag/v2.0)　·　[源码 ZIP](https://github.com/Shilohlar/TiWen/archive/refs/tags/v2.0.zip)

- 支持 Ctrl + V 粘贴截图，常用操作集中到顶部工具栏。
- 新增 AI 参考答案和 1 至 5 道相似题生成，支持按难度选择并整组导出。
- 统一英文、数字和图形标注的字体，修复 Word 二次根式的空白根指数框。

## v1.0 · 首个 Windows 桌面版

**旧版提醒**　该程序固定读写 `E:\题问`，请在有 E 盘的独立测试环境中运行，避免改动现有题库。

**[下载 v1.0 · Windows 64 位 ZIP](https://github.com/Shilohlar/TiWen/releases/download/v1.0/TiWen-v1.0-Windows-x64.zip)**　·　[发布页](https://github.com/Shilohlar/TiWen/releases/tag/v1.0)　·　[源码 ZIP](https://github.com/Shilohlar/TiWen/archive/refs/tags/v1.0.zip)

- 按学段、板块、考点、考试和来源归档题目。
- 支持 AI 识题、重绘配图、保留原图，以及将数学表达式导出为可编辑的 Word 公式。

## 拾题 · 网页原型

**[下载网页原型源码 ZIP](https://github.com/Shilohlar/TiWen/archive/refs/tags/web-prototype.zip)**　·　[运行说明](https://github.com/Shilohlar/TiWen/tree/web-prototype#readme)　·　需 Python 3.12

- 在本机浏览器里导入照片，使用 Windows 中文 OCR 识别文字，校对后分类保存并导出 Word。

---

**归档说明**　早期版本的源码在 v3.2 后补录，提交时间为归档时间。首个桌面版补记为 v1.0，其中 `engine.py` 根据升级脚本还原，并与原程序的编译模块核对。历史版本补充了构建脚本、依赖清单和 README。v1.0 和 v2.0 固定读写 `E:\题问`，请在隔离环境中试用旧版，避免更改现用题库。
