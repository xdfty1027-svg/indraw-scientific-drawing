"""Stage a new version registry without promoting untested drawing commands."""
import argparse
import json
from pathlib import Path
from inspect_features import inspect

ROOT=Path(__file__).resolve().parents[1]


def refresh(output,baseline,registry):
    inventory=inspect()
    old=json.loads(baseline.read_text(encoding='utf-8-sig'))
    rows=json.loads(registry.read_text(encoding='utf-8-sig'))
    added=set(inventory['editor_assets'])-set(old['editor_assets'])
    removed=set(old['editor_assets'])-set(inventory['editor_assets'])
    changed=inventory['version']!=old['version'] or added or removed or inventory['html_labels']!=old['html_labels']
    if changed:
        for row in rows:
            row['previous_validation']={k:row.get(k) for k in ('version','status','evidence')}
            row.update(version=inventory['version'],status='已实现但尚未测试' if row['status']=='已实现并通过实际测试' else row['status'],evidence='新版本待复测')
    output.mkdir(parents=True,exist_ok=False)
    for name,value in [('feature_inventory',inventory),('feature_registry',rows),('changes',dict(previous=old['version'],current=inventory['version'],new_assets=sorted(added),removed_assets=sorted(removed),retest=[r['name'] for r in rows if changed and r['status']=='已实现但尚未测试']))]:
        (output/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('new_directory',type=Path)
    p.add_argument('--baseline',type=Path,default=ROOT/'config/feature_inventory.json')
    p.add_argument('--registry',type=Path,default=ROOT/'config/feature_registry.json')
    a=p.parse_args()
    refresh(a.new_directory,a.baseline,a.registry)
