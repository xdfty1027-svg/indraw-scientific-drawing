"""Check output structure against a target including stereochemistry and optional motifs."""
import argparse
import json
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors


def validate(path,smiles,formula=None,motifs=()):
    mol=Chem.MolFromMolBlock(path.read_text(encoding='utf-8-sig'))
    target=Chem.MolFromSmiles(smiles)
    if mol is None or target is None:
        return dict(passed=False,review='Could not sanitize the exported or target molecule')
    actual=rdMolDescriptors.CalcMolFormula(mol)
    matches={}
    for query in motifs:
        pattern=Chem.MolFromSmarts(query)
        if pattern is None:
            raise ValueError('Invalid SMARTS '+query)
        matches[query]=mol.HasSubstructMatch(pattern,useChirality=True)
    same=Chem.MolToSmiles(mol)==Chem.MolToSmiles(target)
    return dict(passed=same and all(matches.values()) and (not formula or actual==formula),
                formula=actual,isomeric_graph_match=same,motifs=matches,
                unassigned_centers=[i for i,label in Chem.FindMolChiralCenters(mol,includeUnassigned=True) if label=='?'])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mol',type=Path)
    p.add_argument('smiles')
    p.add_argument('--formula')
    p.add_argument('--motif',action='append',default=[])
    a=p.parse_args()
    result=validate(a.mol,a.smiles,a.formula,a.motif)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['passed'] else 1)
