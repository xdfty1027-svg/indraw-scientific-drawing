---
name: indraw-scientific-drawing
description: 用本机 Windows InDraw Office 绘制、编辑和导出科研结构，处理中文或英文的分子、糖链、氨基酸、反应、SMILES 表格和原生 INT 文件。Use for local InDraw scientific drawing and batch export.
---

从本 Skill 根目录运行命令。先执行 `py -X utf8 scripts/detect_indraw.py config/software_config.json`。有差异时检查受影响项目，依照 README 复测后再使用相应适配器。

将自然语言解析成任务清单，保留原文、化学实体、指定立体构型、投影、聚合物连接位点、反应角色、示意或精确结构、样式、布局和输出要求。中英文等价处理。若还原端构型、异构体或来源会改变科学结论，获取用户指定结构或明确记录示例假设。配置见 config/feature_registry.json 和 config/drawing_styles.json。

- SMILES 或表格：生成 name、smiles 两列或 JSON 数组。运行 `py scripts/batch_drawing.py 输入文件 新目录 --formats svg png`。保留分子图、化学验证和原始行号。相同输出目录重跑前检查已生成项目。
- 编辑原生文件或处理 MOL：运行 `py scripts/indraw_controller.py 输入文件 新目录 int svg png`。脚本复制源文件，打开 InDraw 并逐项使用另存为。处理已有文档时先确认目标文件。
- 多步结构变化：按 examples/route.json 准备 stages、labels，运行 `py scripts/draw_reaction.py 任务.json 新文件.cdxml`，再用控制器打开并保存。这个适配器表现线性阶段和标注。检查每个箭头的方向、反应物数量和手性。分支、电子流、条件位置需在编辑器中复核。
- 多糖与分子阵列：参考 tests/prepare_examples.py 的有限链段和坐标布局；链段另注明聚合度、连接序列和还原端。投影式需核对投影约定。不能用无手性六元环代替指定糖。
- 对注册表之外的功能，先检查当前菜单/工具提示及官方说明，再在副本上试用。优先使用有文档且获许可的接口，再用文件交换、可访问控件或有视觉证据的窗口操作。涉及联网、付费或登录时尊重当前账号权限。
- 检查输出文件头、像素与 DPI、SVG 中的向量对象、MOL 回读的分子图与立体化学。复开 INT，在副本中编辑并导出。糖链、配位、聚合物、蛋白质和机理图另作领域复核。报告已执行步骤、输出路径和需复核点。
- 遇到焦点切换、对话框不符或保存超时，保留已生成文件和错误。检查 InDraw 的活动标签及对话框，只在身份匹配后继续。不要向其他窗口发送快捷键。
对请求的结构化记录和执行使用 scripts/task.py、examples/task.json。若需从一张向量图输出白底高清栅格或 PDF，按 README 的 export_files.py 或 export_pdf.py 入口并记录外部转换。化学身份、糖链、示意与导出判据见 references/quality.md；横向、纵向、网格预排使用 scripts/arrange.py。
批量复测前从 config/software_config.json 核对版本。使用 --cleanup、--style ACS 可为目标副本在 InDraw 中应用结构美化及内置 ACS Document 1996。版本变动时使用 scripts/refresh_registry.py 输出新注册表与待复测清单。
