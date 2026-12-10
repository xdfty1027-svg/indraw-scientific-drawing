# 安装和调用

Windows 交互式桌面、已授权的 InDraw、本机 Python 3.9+。文件控制器需要 pywin32。批量与化学验证另外需要 rdkit、numpy、openpyxl、Pillow。将整个目录安装到 Codex 用户 skills 目录，在新聊天输入「用 $indraw-scientific-drawing 把这个表里的 SMILES 导出为可编辑结构和 PNG」。由 Codex 解析中英文需求；命令行入口接收结构化参数。执行期间保持桌面解锁并让 InDraw 使用前台。

从本目录试用：

~~~powershell
py -X utf8 scripts/detect_indraw.py
py scripts/indraw_controller.py examples/ethanol.mol D:/InDraw-output/ethanol int svg png
py scripts/batch_drawing.py examples/amino-acids.json D:/InDraw-output/amino --formats svg png
~~~

CSV/XLSX 使用首行 name、smiles，Excel 默认活动表；TXT/SMI 每行 SMILES 和可选名称；JSON 使用对象数组。批量输入支持 MOL、SDF。INT 直接走控制器，保留箭头和文字。坐标预排和 SMILES 解析在 RDKit 完成，最终保存和图片导出由 InDraw 完成。每个输入创建独立临时副本以保护原件。退出 InDraw 后可删除系统临时目录中的 indraw-* 作业副本。

## 版本维护

scripts/detect_indraw.py 从文件关联发现可执行文件，列出真实类型库、资源、配置文件名。传入旧快照会打印差异。新版本在独立目录运行 tests/live_cases.py 中的用例（修改 dest 指向空目录），重新核对保存对话框格式、快捷键、菜单及输出。以对应版本的验证报告更新注册表；无法自动枚举的画布工具需目视检查。增加功能时在 scripts 中新增适配器并登记来源、参数、版本与测试证据。

详见 references/environment.md、config/feature_registry.json 及 logs/report.md。
## 更多已验证入口

- 中英文统一任务入口：参照 examples/task.json 记录原文，运行 `py scripts/task.py examples/task.json 新目录`。Codex 负责解析；程序执行结构化计划。带样式、特定投影或标注的任务须继续使用原生编辑器，验收完成后交付。
- 横排、纵排或网格：`py scripts/arrange.py examples/fatty-acids.smi 新文件.mol --layout horizontal`，然后使用控制器保存 INT。
- 原生美化：在目标文档副本激活后执行 `py scripts/layout_optimizer.py`。截图模板仅匹配已检验的 8.2.3 工具外观。更改缩放或主题后，先确认工具提示「结构式美化」再重新校准。
- 白底高清图：`py scripts/export_files.py 输入.svg 新文件.png 600` 或 `py scripts/export_files.py 输入.svg 新文件.tiff 1200`。通过 ImageMagick 重新栅格化 InDraw 矢量图，Pillow 写入对应分辨率。8.2.3 原生 TIFF 测试写出了 PNG 编码，直接路径会报告格式不匹配。
- PDF：`py scripts/export_pdf.py 输入.svg 新文件.pdf` 使用本机 Edge 输出，保留可渲染矢量对象和文字；需要化学编辑时使用同一图的 INT 文件。示例 PDF 为一页，包含字体与绘制指令，未发现嵌入位图。EMF 待确认。
- 批处理断点续作：保持源数据、参数和顺序一致，用 `--resume` 指定同一作业目录。程序逐项比对中间 MOL 并补做缺失文件；若故障留有损坏产物，应先隔离该作业的损坏副本。
- 版本升级后：`py scripts/inspect_features.py 新快照.json --compare config/feature_inventory.json` 比较视图、静态标签、模板和工具图标。软件资源名称不代表账号权益或可运行接口。inspect_features.py 只读取归档中的文件索引及 HTML 标签；没有使用软件内部服务调用。
- 质量复核见 references/quality.md。复测离线回归可运行 `py -m unittest discover -s tests -v`。8 个端到端案例另有 tests/live_cases.py；在独立目录验证后用 tests/audit_outputs.py 重建本机注册表与报告。
安装升级检验可用 `py scripts/refresh_registry.py 新的复测目录`。新快照和待复测的注册表写入新目录。原生 ACS 与美化组合调用示例：
~~~powershell
py scripts/indraw_controller.py examples/ethanol.mol D:/InDraw-output/acs int svg png --cleanup --style ACS
~~~
该组合已在 8.2.3 的 Int Document 起始样式、当前屏幕缩放下测试。先保存随机命名的可编辑副本，再定位工具图标与模板菜单文字。原生转 TIFF 返回的错误编码证据为 logs/native-tiff-returned-png.png。可复用案例还包括 examples/glucans/beta-linkages-top.int、examples/projections、examples/lipids 和 examples/amino-individual。20 种氨基酸分别带独立验证结果。
