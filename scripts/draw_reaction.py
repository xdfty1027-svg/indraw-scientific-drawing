"""Create a local CDXML exchange drawing from reaction stages for InDraw."""
from itertools import count
from pathlib import Path
from xml.etree import ElementTree as ET
from rdkit import Chem
from rdkit.Chem import AllChem


def reaction(stages, labels, output):
    if len(stages)!=len(labels)+1 or output.exists():
        raise ValueError("Check stage count or choose a fresh output")
    ids=count(1)
    def node(parent,tag,**attrs):
        return ET.SubElement(parent,tag,id=str(next(ids)),**attrs)
    doc=ET.Element('CDXML',BondLength='20',LineWidth='0.8')
    page=node(doc,'page')
    left=25
    for k,smiles in enumerate(stages):
        mol=Chem.MolFromSmiles(smiles)
        AllChem.Compute2DCoords(mol)
        Chem.Kekulize(mol,clearAromaticFlags=True)
        Chem.WedgeMolBonds(mol,mol.GetConformer())
        pts=mol.GetConformer().GetPositions()
        frag=node(page,'fragment')
        atoms=[]
        for a,(x,y,_) in zip(mol.GetAtoms(),pts):
            attrs=dict(p=f'{left+14*(x-pts[:,0].min()):.2f} {110-14*y:.2f}',Element=str(a.GetAtomicNum()))
            if a.GetFormalCharge():
                attrs['Charge']=str(a.GetFormalCharge())
            atoms.append(node(frag,'n',**attrs).get('id'))
        for b in mol.GetBonds():
            attrs=dict(B=atoms[b.GetBeginAtomIdx()],E=atoms[b.GetEndAtomIdx()],Order=str(int(b.GetBondTypeAsDouble())))
            display={'BEGINWEDGE':'WedgeBegin','BEGINDASH':'WedgedHashBegin'}.get(str(b.GetBondDir()))
            if display:
                attrs['Display']=display
            node(frag,'b',**attrs)
        left+=14*(pts[:,0].max()-pts[:,0].min())+25
        if k<len(labels):
            node(page,'graphic',GraphicType='Line',ArrowType='FullHead',BoundingBox=f'{left+82} 110 {left} 110')
            ET.SubElement(node(page,'t',p=f'{left} 96'),'s').text=labels[k]
            left+=107
    ET.ElementTree(doc).write(output,encoding='utf-8',xml_declaration=True)


if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser()
    p.add_argument('spec',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    reaction(**json.loads(a.spec.read_text(encoding='utf-8-sig')),output=a.output)
