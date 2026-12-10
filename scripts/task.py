"""Execute a Codex-normalized drawing request in a fresh run directory."""
import argparse
import json
from pathlib import Path
from batch_drawing import run
from draw_reaction import reaction
from indraw_controller import convert


def execute(plan, folder):
    required={'request','kind','formats'}
    if not required.issubset(plan) or not isinstance(plan['request'],str):
        raise ValueError('Provide request, kind and formats')
    formats=plan['formats']
    if not isinstance(formats,list) or any(f not in ('int','svg','png','mol','sdf','cdx','cdxml','jpg') for f in formats):
        raise ValueError('Unsupported native format; see export_files.py and export_pdf.py')
    if plan['kind'] not in ('structures','file','batch','reaction'):
        raise ValueError('No adapter for this task')
    if any(key in plan for key in ('style','projection','layout','annotations')):
        raise ValueError('Apply requested presentation in the editor and verify it separately; automatic plan execution would omit it')
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'task.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
    if plan['kind']=='structures':
        path=folder/'structures.json'
        path.write_text(json.dumps(plan['structures'],ensure_ascii=False),encoding='utf-8')
        run(path,folder/'drawings',formats)
    elif plan['kind']=='batch':
        run(Path(plan['file']),folder/'drawings',formats)
    else:
        if plan['kind']=='reaction':
            path=folder/'reaction.cdxml'
            reaction(plan['stages'],plan['labels'],path)
        else:
            path=Path(plan['file'])
        convert(path,folder/'drawings',list(dict.fromkeys(['int']+formats)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('json',type=Path)
    parser.add_argument('new_folder',type=Path)
    args=parser.parse_args()
    execute(json.loads(args.json.read_text(encoding='utf-8-sig')),args.new_folder)
