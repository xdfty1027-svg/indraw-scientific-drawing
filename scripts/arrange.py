"""Lay out molecules using their 2-D bounding boxes and create an InDraw input MOL."""
import argparse
import math
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import AllChem
from rdkit.Geometry import Point3D
from batch_drawing import records


def arrange(source,output,layout,columns,gap):
    if output.exists() or columns<1 or gap<=0:
        raise ValueError('Choose a new file and positive spacing and column count')
    molecules=[]
    for row in records(source):
        mol=row.get('mol') or Chem.MolFromSmiles(row['smiles'])
        if mol is None:
            raise ValueError('Invalid molecule')
        if not mol.GetNumConformers() or mol.GetConformer().Is3D():
            AllChem.Compute2DCoords(mol)
        molecules.append(mol)
    if not molecules:
        raise ValueError('Empty input')
    cols={'horizontal':len(molecules),'vertical':1,'grid':columns}[layout]
    coords=[m.GetConformer().GetPositions() for m in molecules]
    widths=[p[:,0].max()-p[:,0].min() for p in coords]
    heights=[p[:,1].max()-p[:,1].min() for p in coords]
    dx=max(widths)+gap
    dy=max(heights)+gap
    for i,(mol,points) in enumerate(zip(molecules,coords)):
        x0=points[:,0].min()+widths[i]/2
        y0=points[:,1].min()+heights[i]/2
        for j,(x,y,z) in enumerate(points):
            mol.GetConformer().SetAtomPosition(j,Point3D(x-x0+(i%cols)*dx,y-y0-(i//cols)*dy,0))
    sheet=molecules[0]
    for mol in molecules[1:]:
        sheet=Chem.CombineMols(sheet,mol)
    with output.open('x',encoding='utf-8') as writer:
        writer.write(Chem.MolToMolBlock(sheet))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--layout',choices=['horizontal','vertical','grid'],default='grid')
    p.add_argument('--columns',type=int,default=5)
    p.add_argument('--gap',type=float,default=4.5)
    a=p.parse_args()
    arrange(a.input,a.output,a.layout,a.columns,a.gap)
