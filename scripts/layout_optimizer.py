"""Find the verified InDraw cleanup icon on the active editor, then clean selection."""
import ctypes
import time
from pathlib import Path
import numpy as np
from PIL import Image,ImageGrab
import win32api
from indraw_controller import gui,win32com


def locate(asset, height=170, fraction=.33):
    ctypes.windll.user32.SetProcessDPIAware()
    owner=gui.FindWindow('Chrome_WidgetWin_1','InDraw')
    if not owner or gui.GetForegroundWindow()!=owner:
        raise RuntimeError('Activate the intended InDraw copy first')
    x,y,r,b=gui.GetWindowRect(owner)
    toolbar=np.asarray(ImageGrab.grab((x,y,r,min(y+height,b))).convert('RGB'))
    sample=np.asarray(Image.open(Path(__file__).resolve().parents[1]/'assets'/asset).convert('RGB'))
    sy,sx=np.unravel_index(sample.mean(axis=2).argmin(),sample.shape[:2])
    hits=[]
    for j,i in np.argwhere(np.all(toolbar==sample[sy,sx],axis=2)):
        top,left=int(j-sy),int(i-sx)
        if top>=0 and left>=0 and np.array_equal(toolbar[top:top+sample.shape[0],left:left+sample.shape[1]],sample):
            hits.append((x+left+round(sample.shape[1]*fraction),y+top+sample.shape[0]//2))
    if len(hits)!=1:
        raise RuntimeError('Inspect the cleanup tooltip and recalibrate the toolbar template for this DPI')
    return owner,hits[0]


def click(owner,point):
    if gui.GetForegroundWindow()!=owner or gui.GetAncestor(gui.WindowFromPoint(point),2)!=owner:
        raise RuntimeError('Toolbar is covered')
    win32api.SetCursorPos(point)
    win32api.mouse_event(2,0,0)
    win32api.mouse_event(4,0,0)


def clean():
    owner,point=locate('cleanup-8.2.3.png')
    win32com.client.Dispatch('WScript.Shell').SendKeys('^a')
    time.sleep(.25)
    click(owner,point)


def acs():
    click(*locate('style-int-8.2.3.png',fraction=.78))
    time.sleep(.5)
    click(*locate('style-acs-row-8.2.3.png',height=480,fraction=.5))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('action',nargs='?',default='clean',choices=['clean','acs'])
    action=parser.parse_args().action
    (acs if action=='acs' else clean)()

