"""Print a trusted InDraw SVG at its native physical size using local Edge."""
import argparse
import os
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET


def export(svg,output):
    if output.exists():
        raise FileExistsError(output)
    content=svg.read_text(encoding='utf-8-sig')
    root=ET.fromstring(content)
    if root.tag.rsplit('}',1)[-1]!='svg':
        raise ValueError('Expected SVG')
    width,height=[float(root.get(key)) for key in ('width','height')]
    exe=Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'
    with tempfile.TemporaryDirectory() as work:
        work=Path(work)
        html=work/'drawing.html'
        html.write_text(f'<meta charset="utf-8"><style>@page{{size:{width}px {height}px;margin:0}}body{{margin:0}}svg{{display:block}}</style>'+content,encoding='utf-8')
        pdf=work/'drawing.pdf'
        subprocess.run([str(exe),'--headless','--disable-gpu','--no-first-run','--no-pdf-header-footer',
                        '--user-data-dir='+str(work/'profile'),'--print-to-pdf='+str(pdf),html.as_uri()],check=True,timeout=90,capture_output=True)
        data=pdf.read_bytes()
        if not data.startswith(b'%PDF'):
            raise ValueError('Invalid PDF')
        with output.open('xb') as file:
            file.write(data)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('svg',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    export(a.svg,a.output)
