"""Prepare 2-D exchange structures and verify InDraw's MOL round trip."""
import csv
import json
import re
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors
from indraw_controller import convert, verify_format


def records(path):
    ext = path.suffix.lower()
    if ext == '.xlsx':
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            rows = iter(book.active.values)
            header = next(rows)
            yield from (dict(zip(header,row)) for row in rows if any(row))
        finally:
            book.close()
    elif ext == '.csv':
        with path.open(encoding='utf-8-sig',newline='') as file:
            yield from csv.DictReader(file)
    elif ext == '.json':
        yield from json.loads(path.read_text(encoding='utf-8-sig'))
    elif ext in ('.txt','.smi','.smiles'):
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            if line.strip():
                fields = line.split(maxsplit=1)
                yield dict(smiles=fields[0],name=fields[-1] if len(fields)>1 else 'structure')
    elif ext in ('.sdf','.mol'):
        for i,mol in enumerate(Chem.ForwardSDMolSupplier(__import__('io').BytesIO(path.read_bytes()),removeHs=False),1):
            if mol is None:
                raise ValueError(f'Invalid record {i}')
            yield dict(name=mol.GetProp('_Name'),mol=mol)
    else:
        raise ValueError(ext)


def run(path,folder,formats,resume=False):
    folder.mkdir(parents=True,exist_ok=resume)
    for i,row in enumerate(records(path),1):
        mol = row.get('mol') or Chem.MolFromSmiles(row['smiles'])
        if mol is None:
            raise ValueError(f'Invalid SMILES at {i}')
        name = re.sub(r'[^\w-]+','_',str(row.get('name') or 'structure'))[:64]
        stem = f'{i:03}-{name}'
        work = folder/stem
        work.mkdir(exist_ok=resume)
        if not mol.GetNumConformers() or mol.GetConformer().Is3D():
            AllChem.Compute2DCoords(mol)
        source = work/(stem+'.mol')
        block = Chem.MolToMolBlock(mol)
        if source.exists():
            if source.read_text(encoding='utf-8') != block:
                raise ValueError('Resume input changed: '+stem)
        else:
            source.write_text(block,encoding='utf-8')
        dest = work/'output'
        wanted = list(dict.fromkeys(['int','mol']+formats))
        outputs = [dest/(stem+'.'+ext) for ext in wanted]
        missing = [ext for ext,p in zip(wanted,outputs) if not p.exists()]
        if missing:
            convert(source,dest,missing)
        for artifact in outputs:
            verify_format(artifact)
        recovered = Chem.MolFromMolBlock(next(p for p in outputs if p.suffix=='.mol').read_text(encoding='utf-8-sig'))
        ok = recovered is not None and Chem.MolToSmiles(mol)==Chem.MolToSmiles(recovered)
        report = dict(name=name,formula=rdMolDescriptors.CalcMolFormula(mol),graph_and_stereo_match=ok)
        (work/'validation.json').write_text(json.dumps(report,ensure_ascii=False),encoding='utf-8')
        if not ok:
            raise ValueError(f'Round trip mismatch: {stem}')


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path)
    p.add_argument('new_folder',type=Path)
    p.add_argument('--formats',nargs='*',default=['svg','png'])
    p.add_argument('--resume',action='store_true')
    a=p.parse_args()
    run(a.input,a.new_folder,a.formats,a.resume)



