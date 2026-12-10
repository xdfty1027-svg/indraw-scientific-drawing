"""Add linkage labels to an editable glucan exchange diagram."""
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from rdkit import Chem
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from draw_reaction import reaction

base=Path(__file__).resolve().parents[1]/'examples'
a='OC[C@H]1O[C@H]2[C@H](O)[C@@H](O)[C@@H]1O'
b='OC[C@H]1O[C@H]3[C@H](O)[C@@H](O)[C@@H]1O'
branch='O3C[C@H]1O[C@H]4[C@H](O)[C@@H](O)[C@@H]1O2'
end='OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O4'
branched=Chem.MolFromSmiles('.'.join([a,b,branch,end]))
from rdkit.Chem import AllChem
AllChem.Compute2DCoords(branched)
(base/'amylopectin-branch.mol').write_text(Chem.MolToMolBlock(branched),encoding='utf-8')

mol=Chem.MolFromMolBlock((base/'mixed-beta-glucan-fragment.mol').read_text())
s=Chem.MolToSmiles(mol)
mol=Chem.MolFromSmiles(s)
file=base/'beta-linkages-top.cdxml'
reaction([s],[],file)
tree=ET.parse(file)
page=tree.find('page')
nodes=page.findall('fragment/n')
xy=[tuple(map(float,n.get('p').split())) for n in nodes]
num=max(int(n.get('id','0')) for n in tree.iter())+1
for oxygen in mol.GetAtoms():
    neighbors=list(oxygen.GetNeighbors())
    if oxygen.GetAtomicNum()!=8 or oxygen.IsInRing() or len(neighbors)!=2:
        continue
    # Distance to O5 within the acceptor ring distinguishes C3 (3) from C4 (2 via C5).
    distances=[]
    for atom in neighbors:
        ring=next(r for r in mol.GetRingInfo().AtomRings() if atom.GetIdx() in r)
        k=next(i for i in ring if mol.GetAtomWithIdx(i).GetAtomicNum()==8)
        distances.append(len(Chem.GetShortestPath(mol,atom.GetIdx(),k))-1)
    position={2:4,3:3}[max(distances)]
    x,y=xy[oxygen.GetIdx()]
    above=min(b for _,b in xy)-36
    ET.SubElement(page,'graphic',id=str(num),GraphicType='Line',BoundingBox=f'{x} {above+4} {x} {y-11}')
    text=ET.SubElement(page,'t',id=str(num+1),p=f'{x-24} {above-5}')
    ET.SubElement(text,'s').text=f'β-(1→{position})'
    num+=2
tree.write(file,encoding='utf-8',xml_declaration=True)

