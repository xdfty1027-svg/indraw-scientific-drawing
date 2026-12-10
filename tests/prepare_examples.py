"""Generate example inputs, with finite glucan fragments and L amino acids."""
import json
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import AllChem
from rdkit.Geometry import Point3D
ROOT=Path(__file__).resolve().parents[1]/'examples'


def sheet(name, molecules, cols=5):
    combined=None
    for i,m in enumerate(molecules):
        AllChem.Compute2DCoords(m)
        c=m.GetConformer()
        pts=c.GetPositions()
        for j,(x,y,z) in enumerate(pts):
            c.SetAtomPosition(j,Point3D(x-pts[:,0].min()+(i%cols)*13,y-pts[:,1].min()-(i//cols)*10,0))
        combined=m if combined is None else Chem.CombineMols(combined,m)
    (ROOT/(name+'.mol')).write_text(Chem.MolToMolBlock(combined),encoding='ascii')


def glucan(links):
    # Grow at the reducing end. Each incoming C1 connects to O3 or O4.
    rings=[]
    for idx in range(len(links)+1):
        incoming=links[idx-1][1] if idx else None
        donor=links[idx][0] if idx<len(links) else 'b'
        anomer='[C@@H]' if donor=='b' else '[C@H]'
        # Ring traversal: C5-O5-C1-C2-C3-C4. Ring closures join donor C1 to acceptor O.
        c1=(str(idx+2) if idx<len(links) else '(O)')
        o3='O'+(str(idx+1) if incoming==3 else '')
        o4='O'+(str(idx+1) if incoming==4 else '')
        rings.append('OC[C@H]1O'+anomer+c1+'[C@H](O)[C@@H]('+o3+')[C@@H]1'+o4)
    return Chem.MolFromSmiles('.'.join(rings))


if __name__=='__main__':
    sheet('phenol-acetamide',[Chem.MolFromSmiles(x) for x in ['Oc1ccccc1','CC(=O)N']])
    sheet('beta-D-glucopyranose',[glucan([])])
    for name,links in [('amylose-fragment',[('a',4),('a',4)]),('mixed-beta-glucan-fragment',[('b',3),('b',4)])]:
        sheet(name,[glucan(links)])
    codes='ACDEFGHIKLMNPQRSTVWY'
    sheet('amino-acids-20',[Chem.MolFromSequence(c) for c in codes])
    rows=[dict(name=c,smiles=Chem.MolToSmiles(Chem.MolFromSequence(c))) for c in codes]
    (ROOT/'amino-acids.json').write_text(json.dumps(rows,indent=2))

