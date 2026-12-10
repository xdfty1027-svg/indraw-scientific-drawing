"""Render white publication rasters from a trusted local InDraw SVG via ImageMagick."""
import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image


def render(svg,output,dpi):
    if output.exists() or svg.suffix.lower()!='.svg' or output.suffix.lower() not in ('.png','.tif','.tiff'):
        raise ValueError('Supply an InDraw SVG and a new PNG or TIFF destination')
    with TemporaryDirectory() as tmp:
        intermediate=Path(tmp)/'render.png'
        subprocess.run(['magick','-background','white','-density',str(dpi),str(svg.resolve()),'-alpha','remove','-alpha','off',str(intermediate)],check=True)
        with Image.open(intermediate) as im, output.open('xb') as dest:
            im.convert('RGB').save(dest,format='PNG' if output.suffix.lower()=='.png' else 'TIFF',dpi=(dpi,dpi))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('svg',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('dpi',type=int,choices=[300,600,1200])
    a=p.parse_args()
    render(a.svg,a.output,a.dpi)
