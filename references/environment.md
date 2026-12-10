# 软件与接口证据

原环境 8.2.2，升级后可执行文件产品版本 8.2.3.0。客户端配置的更新源提供 8.2.3 缓存包，SHA-512 与清单匹配，Authenticode 发布者为 Shanghai Integle Informatics Sci-Tech Co., Ltd.。清单中的最新详细变更节标为 8.2.2。配置目录及安装资源见版本快照。仅记录配置文件名，避免收录用户账户及历史数据。

Windows 的 indraw.mol 和 indraw.int open 动词使用带一个文件路径参数的 indraw.exe。控制器使用这一入口，编辑器内 Ctrl+Shift+S 调出原生 Save As，按控件类型和文件名验证后选择格式。UI Automation 对 8.2.2 首页主要暴露 Pane；原生文件框提供 Edit、ComboBox 和保存按钮。ExeApp.tlb 确有 Office/OLE 交换方法，见 config/software_config.json。当前证据未建立可用于通用绘图的公开 COM 对象模型或批量渲染 CLI。

首页包括 InDraw、InTable 和 InSequence。安装资源含四个 PDB 示例。模板和用户科研项目未复制进 Skill。注册表区分官方说明、用户需求和实际输出。8.2.2 保存框提供 INT、CDX、CDXML、SDF、MOL、V3000 MOL、PNG、JPEG、TIFF、SVG；All Files 仅为过滤项。未验证直接输出 EMF、PDF 或可调 DPI。PNG 实例 DPI 来自文件元数据。

官方资料：[使用指南](https://www.integle.com/static/indraw-guide)，[功能介绍](https://www.integle.com/static/indraw)，[客户端更新清单](http://in.indraw.integle.com/app/latest.yml)。
