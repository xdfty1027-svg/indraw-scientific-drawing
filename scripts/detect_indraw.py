"""Snapshot local installation evidence; compare snapshots after updates."""
import json
import os
import platform
import sys
from pathlib import Path
import pythoncom
from win32api import GetFileVersionInfo
from indraw_controller import executable


def scan():
    exe=executable()
    info=GetFileVersionInfo(str(exe),'\\')
    version=[info['ProductVersionMS']>>16,info['ProductVersionMS']&65535,info['ProductVersionLS']>>16,info['ProductVersionLS']&65535]
    root=exe.parent
    types={}
    for file in root.glob('*.tlb'):
        lib=pythoncom.LoadTypeLib(str(file))
        for i in range(lib.GetTypeInfoCount()):
            t=lib.GetTypeInfo(i)
            types[lib.GetDocumentation(i)[0]]=[t.GetDocumentation(t.GetFuncDesc(j).memid)[0] for j in range(t.GetTypeAttr().cFuncs)]
    return dict(executable=str(exe),version='.'.join(map(str,version)),os=platform.platform(),
                examples=[p.name for p in (root/'resources/examples').glob('*')],
                config_files=[p.name for p in (Path(os.environ['APPDATA'])/'indrawConfig').glob('*.json')],
                type_library=types,resources=[p.name for p in (root/'resources').iterdir()])


if __name__=='__main__':
    snapshot=scan()
    if len(sys.argv)>1:
        old=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
        print(json.dumps({k:v for k,v in snapshot.items() if old.get(k)!=v},ensure_ascii=False,indent=2))
    else:
        print(json.dumps(snapshot,ensure_ascii=False,indent=2))
