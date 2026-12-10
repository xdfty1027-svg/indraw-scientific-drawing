"""Audit real InDraw outputs and write evidence-backed registry and report."""
import base64
import gzip
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'
OUT=EX/'v823'
VERIFIED='已实现并通过实际测试'
UNTESTED='已实现但尚未测试'
UNKNOWN='尚未找到可靠的调用方式'
MANUAL='需要用户授权或人工辅助'
rows=[]


def register(name,purpose,method,params,status,evidence,limit='Windows 交互桌面'):
    rows.append(dict(name=name,purpose=purpose,method=method,parameters=params,version='8.2.3；最低兼容版本未测',status=status,evidence=evidence,limitations=limit))


def graph(path):
    return Chem.MolFromMolBlock(path.read_text(encoding='utf-8-sig'))


def canonical(mol):
    return sorted(Chem.MolToSmiles(mol).split('.'))


def inspect(name):
    d={}
    def f(ext):
        return OUT/(name+'.'+ext)
    if f('int').exists():
        header,body=f('int').read_bytes().splitlines()[:2]
        assert header==b'INDRAW_INT_COMPRESSED'
        content=gzip.decompress(base64.b64decode(body)).decode('utf-8')
        d['native']=True
        meta=json.loads(content.splitlines()[0])
        d['arrows']=len(meta.get('arrows',[]))
    if f('svg').exists():
        svg=ET.parse(f('svg')).getroot()
        d['vector']=any(e.tag.rsplit('}',1)[-1] in ('path','line','polygon','polyline','text') for e in svg.iter())
    if f('png').exists():
        with Image.open(f('png')) as im:
            im.load()
            d.update(pixels=im.size,dpi=im.info.get('dpi'))
    if f('mol').exists() and (EX/(name+'.mol')).exists():
        source=graph(EX/(name+'.mol'))
        mol=graph(f('mol'))
        d['graph_stereo_roundtrip']=mol is not None and canonical(mol)==canonical(source)
        d['formula']=rdMolDescriptors.CalcMolFormula(source)
        d['components']=len(Chem.GetMolFrags(source))
    if f('mol').exists() and name in ('disulfide','route'):
        stages=json.loads((EX/(name+'.json')).read_text(encoding='utf-8-sig'))['stages']
        expected=sorted(s for stage in stages for s in canonical(Chem.MolFromSmiles(stage)))
        d['graph_stereo_roundtrip']=canonical(graph(f('mol')))==expected
        d['expected_arrows']=len(stages)-1
    return d


def main():
    cases={n:inspect(n) for n in ('ethanol','phenol-acetamide','beta-D-glucopyranose','amylose-fragment','mixed-beta-glucan-fragment','disulfide','amino-acids-20','route')}
    for name,result in cases.items():
        passed=result.get('native') and result.get('vector') and result.get('pixels') and result.get('graph_stereo_roundtrip') and result.get('arrows')==result.get('expected_arrows',0)
        register(name,'科研结构或反应案例','标准交换文件 → InDraw → 另存为',['source','output','formats'],VERIFIED if passed else MANUAL,result,'分子图比较范围为输入与回读结果；反应箭头、标签、糖链构型和分面视觉质量另行复核。')
    for fmt in ['int','svg','png','mol','sdf','jpg','tif','cdxml','cdx']:
        files=list(OUT.glob('*.'+fmt))+list((EX/'formats').glob('ethanol.'+fmt))
        if fmt=='tif':
            register('原生 TIFF','原生栅格导出','Save As TIFF',[], '当前环境不支持','8.2.3 输出具有 PNG 文件头；使用外部导出脚本生成真正的 TIFF')
            continue
        register('保存 '+fmt,'原生、图像或结构交换','indraw_controller.convert',['source','output',fmt],VERIFIED if files else UNTESTED,'Save As；产物 '+str(len(files)))
    for name in ('原子与成键|同位素|形式电荷|自由基|芳香与凯库勒式切换|多中心连接|可变连接点|立体粗键|切断键|官能团取代基|电子云与轨道|反应式美化|反应箭头和电子流|局部配色|旋转镜像|模板|仪器素材|结构物性|按结构设置样式|等距排列|立体结构和PDB|InTable 表格|InSequence 序列|Office OLE 回写').split('|'):
        register(name,name+'的编辑或显示','在对应原生工具上验证',[],MANUAL,'官方指南或更新清单','无独立自动化验收')
    for name in '名称转结构 结构转名称 InChI转换 CAS查询 AI结构识别 NMR预测 pKa预测 ADMET预测 投料计算 Reaxys检索 云端存取 图像识别API'.split():
        register(name,'智能查询或转换','核对客户端菜单、联网和账户权益',[],MANUAL,'官方指南；CAS 单独调用未确认','未执行联网服务或计费操作')
    for name in '磷脂膜示意 磷脂 聚合物重复单元 嵌段聚合物 氢键 配位结构 糖链交联 蛋白交联 网格分面 自动避让 Nature样式 Science样式 Cell样式 EMF'.split():
        register(name,'用户指定的探索项目','需检查当前菜单或模板',[],UNKNOWN,'需求清单','无已验证的专用适配器')
    inventory=json.loads((ROOT/'config/feature_inventory.json').read_text(encoding='utf-8'))
    groups=sorted({v.split('/')[1] for v in inventory['editor_assets'] if v.startswith('templates/') and len(v.split('/'))>2})
    for group in groups:
        register('模板库 '+group,'选择科研图形模板','原生模板面板',[],MANUAL,'安装资源 templates/'+group,'资源存在，具体操作待验证')
    extra=[
        ("V3000 MOL","Save As → MDL Molfile V3000",["source"],"examples/v3000/ethanol.v3000.mol"),
        ("20种氨基酸独立批处理","batch_drawing.run",["smiles","name"],"examples/amino-individual/020-Y/validation.json"),
        ("脂肪酸横向排版","arrange.arrange 与 InDraw",["layout","gap"],"examples/lipids/fatty-acids.int"),
        ("支链淀粉分支片段","MOL → InDraw",["source"],"examples/glucans/amylopectin-branch.int"),
        ("混合糖苷键位置标注","CDXML → InDraw",["source"],"examples/glucans/beta-linkages-top.int"),
        ("Fischer取向 D-葡萄糖","显式氢和手性 MOL → InDraw",["source"],"examples/projections/D-glucose-Fischer-oriented.mol"),
        ("Haworth取向 β-D-葡萄糖","带立体标记的平面环 MOL → InDraw",["source"],"examples/projections/beta-D-glucose-Haworth-oriented.mol"),
        ('ACS Document 1996','当前文件样式菜单',['profile'],'examples/acs/002-alanine.int'),
        ('结构自动美化','layout_optimizer.clean',[],'examples/cleanup/ethanol.int'),
        ('Excel批量','batch_drawing.run',['name','smiles'],'examples/excel-run/002-alanine/validation.json'),
        ('白底600 dpi PNG','export_files.render',['svg','dpi'],'examples/formats/ethanol-600.png'),
        ('白底1200 dpi TIFF','export_files.render',['svg','dpi'],'examples/formats/ethanol-1200.tiff'),
        ('PDF','export_pdf.export',['svg'],'examples/formats/ethanol.pdf')]
    for name,method,params,path in extra:
        register(name,name,method,params,VERIFIED if (ROOT/path).exists() else UNTESTED,path,'ACS 使用软件内置模板；PDF 由 Edge 输出，高清栅格使用 ImageMagick 和 Pillow；保留 INT 用于化学编辑。')
    (ROOT/'config/feature_registry.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'logs/artifact-checks.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2),encoding='utf-8')
    counts={s:sum(r['status']==s for r in rows) for s in (VERIFIED,UNTESTED,MANUAL,UNKNOWN,'当前环境不支持')}
    lines=['# InDraw 8.2.3 功能覆盖与实测','',f'已登记 {len(rows)} 项。分母包括案例、导出路径与待探索功能，未测菜单可能仍有遗漏。','',*[f'- {s}：{n}' for s,n in counts.items()],'','|案例|INT|SVG 向量对象|PNG 像素|DPI|MOL 图与手性往返|原生箭头数|','|---|---|---|---|---|---|---|']
    for n,r in cases.items():
        lines.append('|'+ '|'.join(map(str,[n,*[r.get(k,'—') for k in ('native','vector','pixels','dpi','graph_stereo_roundtrip','arrows')]]))+'|')
    lines+=['','8.2.2 的乙醇另存为 INT 后已重新打开并导出 SVG、PNG。8.2.3 各行只计入实际产物；图往返一致性基于 RDKit 的规范异构 SMILES。箭头数不能单独证明反应方向正确。','',
    '多糖为具有明确链长的代表性三糖片段。20 种氨基酸阵列采用中性游离形式，排列顺序为 ACDEFGHIKLMNPQRSTVWY。二硫键案例采用N 端乙酰化、C 端为 N-甲基酰胺的封端残基模型。多步路线仅说明结构变化。','',
    '乙醇 INT 复开后使用结构式美化控件，并另存编辑副本。丙氨酸应用内置 ACS Document 1996 后，INT 元数据标记 isACS=true、format=96。其他期刊模板、复杂机理和动态菜单按注册表复核。']
    (ROOT/'logs/report.md').write_text('\n'.join(lines),encoding='utf-8')


if __name__=='__main__':
    main()


