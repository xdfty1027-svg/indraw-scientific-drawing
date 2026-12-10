"""Discover public-facing controls from the installed editor's HTML and compare inventories."""
import argparse
import json
import struct
from html.parser import HTMLParser
from pathlib import Path
from indraw_controller import executable
from detect_indraw import scan


class Labels(HTMLParser):
    def __init__(self):
        super().__init__()
        self.labels=set()

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        for key in ('title','aria-label','data-original-title','data-tooltip'):
            value=attrs.get(key)
            if value and len(value)<160:
                self.labels.add(value.strip())


def inspect():
    result=scan()
    with (executable().parent/'resources/app.asar').open('rb') as archive:
        _,offset,_,length=struct.unpack('<4I',archive.read(16))
        root=json.loads(archive.read(length))['files']['views']['files']
        groups={}
        def walk(tree,prefix):
            for name,entry in tree.items():
                path=prefix+'/'+name
                if 'files' in entry:
                    walk(entry['files'],path)
                elif name in ('index.html','index_helm.html') and 'offset' in entry:
                    archive.seek(8+offset+int(entry['offset']))
                    parser=Labels()
                    parser.feed(archive.read(entry['size']).decode('utf-8',errors='replace'))
                    groups[path]=sorted(parser.labels)
        walk(root,'views')
        images=root['draw']['files']['src']['files']['images']['files']
        def filenames(tree):
            for name,entry in tree.items():
                if 'files' in entry:
                    for child in filenames(entry['files']):
                        yield name+'/'+child
                else:
                    yield name
        result.update(views=sorted(root),html_labels=groups,editor_assets=sorted(filenames(images)))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--compare',type=Path)
    args=p.parse_args()
    current=inspect()
    if args.compare:
        old=json.loads(args.compare.read_text(encoding='utf-8-sig'))
        labels=lambda d:{v for group in d['html_labels'].values() for v in group}
        current['changes']=dict(added=sorted(labels(current)-labels(old)),removed=sorted(labels(old)-labels(current)),previous_version=old['version'],new_assets=sorted(set(current['editor_assets'])-set(old.get('editor_assets',[]))),removed_assets=sorted(set(old.get('editor_assets',[]))-set(current['editor_assets'])))
    with args.output.open('x',encoding='utf-8') as out:
        json.dump(current,out,ensure_ascii=False,indent=2)

