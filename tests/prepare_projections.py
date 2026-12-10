"""Prepare checked Fischer-oriented and Haworth-oriented D-glucose structures."""
from pathlib import Path
from rdkit import Chem
from rdkit.Geometry import Point3D
from rdkit.Chem import rdMolDescriptors
ROOT=Path(__file__).resolve().parents[1]/'examples'


def write(m,coords,name):
    c=Chem.Conformer(m.GetNumAtoms())
    c.Set3D(False)
    for i,(x,y) in enumerate(coords):
        c.SetAtomPosition(i,Point3D(x,y,0))
    m.AddConformer(c)
    block=Chem.MolToMolBlock(m)
    back=Chem.MolFromMolBlock(block)
    if Chem.MolToSmiles(back)!=Chem.MolToSmiles(Chem.RemoveHs(m)):
        raise ValueError('Projection stereo round trip failed')
    with (ROOT/(name+'.mol')).open('x',encoding='ascii') as f:
        f.write(block)


def fischer():
    m=Chem.MolFromSmiles('O=C[C@H](O)[C@@H](O)[C@H](O)[C@H](O)CO')
    centers=[2,4,6,8]
    for idx,(pos,desired) in enumerate(zip(centers,'RSRR')):
        a=m.GetAtomWithIdx(pos)
        if a.GetProp('_CIPCode')!=desired:
            a.InvertChirality()
    Chem.AssignStereochemistry(m,cleanIt=True,force=True)
    assert [m.GetAtomWithIdx(i).GetProp('_CIPCode') for i in centers]==list('RSRR')
    m=Chem.AddHs(m,onlyOnAtoms=centers)
    coords=[(1,8.1),(0,7.5),(0,6),(1.5,6),(0,4.5),(-1.5,4.5),(0,3),(1.5,3),(0,1.5),(1.5,1.5),(0,0),(1.3,-.75)]
    for i,sign in enumerate([1,-1,1,1]):
        coords.append((-sign*1.5,6-i*1.5))
    write(m,coords,'D-glucose-Fischer-oriented')


def haworth():
    m=Chem.MolFromSmiles('OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O')
    assert Chem.MolToInchiKey(m)=='WQZGKKKJIJFFOK-VFUOTHLCSA-N'
    coords=[(-2.2,3),(-1.2,2.5),(-1.2,1),(1.2,1),(2,0),(2,1.4),(1.2,-1),(1.2,-2.4),(-1.2,-1),(-1.2,.4),(-2,0),(-2,-1.4)]
    write(m,coords,'beta-D-glucose-Haworth-oriented')


if __name__=='__main__':
    fischer()
    haworth()

