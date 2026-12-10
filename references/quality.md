# 绘图与质量验收

## 身份与立体化学

将「葡萄糖」「亚麻酸」等名称解析到具体构型。「α-亚麻酸」与「γ-亚麻酸」区分双键位置。示例环状 β-D-葡萄糖回读 InChIKey 为 WQZGKKKJIJFFOK-VFUOTHLCSA-N，与 [PubChem CID 64689](https://pubchem.ncbi.nlm.nih.gov/compound/64689) 一致。绘制其他异构体时按相应身份重新验收。

`scripts/validate_structure.py 输出.mol 目标SMILES --formula 分子式 --motif SMARTS` 对导出 MOL 执行 RDKit 价态/芳香性解析、含手性的分子图比较、分子式和官能团匹配。含未定立体中心时查看 unassigned_centers。目标 SMILES 本身的来源仍需核对。配合物、多中心键、聚合物 SGroup、互变异构、不同质子化状态、糖苷键位点和反应机理均需特定复核。

真实分子使用明确的连接、键级和手性；通用残基、R 基、重复单元、非共价作用和机制示意记录在图注中。多糖示例只画三个葡萄糖残基；直链淀粉模型中两处为 α-(1→4)，混合连接模型依次为 β-(1→3) 和 β-(1→4)，均选择 β 构型还原端。片段没有给出天然样品的聚合度或连接比例。

## 样式与输出

实测 InDraw 中「当前文件样式 → ACS Document 1996」可应用到文件并影响键长与字号。该名称来自软件模板，不能据此推断特定期刊现行投稿要求。config/drawing_styles.json 中 ACS 参数取自应用后的原生文件。其余期刊使用具体刊物提供的现行模板或用户参数。默认科研样式为黑色、白底、统一键长/字号/间隔。InDraw 的 PNG 导出可含透明区域，在要求白底时从同一次导出的 SVG 运行 export_files.py。

检查 PNG 实际像素、DPI 与透明度，SVG 的 viewBox 与矢量元素，PDF 的页面尺寸、文字和矢量路径。查看渲染结果的楔键、字号、箭头与裁切。MOL/SDF 可以保存连接和立体信息，反应箭头、标签和样式需保留 INT。SVG/PDF/EMF 图形编辑性与化学结构编辑性分别报告。
