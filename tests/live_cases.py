import sys,json,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from indraw_controller import convert
folder=Path(__file__).resolve().parents[1]/'examples'
for name in ('ethanol','phenol-acetamide','beta-D-glucopyranose','amylose-fragment','mixed-beta-glucan-fragment','disulfide','amino-acids-20','route'):
    path=next(x for x in folder.glob(name+'.*') if x.suffix in ['.mol','.cdxml'])
    dest=folder/'v823'
    try:
        formats=[ext for ext in ('int','svg','png','mol') if not (dest/(name+'.'+ext)).exists()]
        if formats:
            print(convert(path,dest,formats),flush=True)
    except Exception as exc:
        print(name,repr(exc),flush=True)
        break
