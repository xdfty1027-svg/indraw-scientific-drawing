"""Windows InDraw file-association and Save As adapter."""
import argparse
import ctypes
import re
import shutil
import subprocess
import tempfile
import time
import winreg
from pathlib import Path

import win32com.client
import win32gui as gui
import win32process
import pywintypes

send = ctypes.windll.user32.SendMessageW


def executable():
    with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r'indraw.mol\shell\open\command') as key:
        command = winreg.QueryValue(key, None)
    match = re.fullmatch(r'"([^"]+)"\s+"%1"', command.strip())
    if not match or not Path(match[1]).is_file():
        raise RuntimeError("Inspect the MOL association before running.")
    return Path(match[1])


def caption(handle):
    buffer = ctypes.create_unicode_buffer(4096)
    send(handle, 13, len(buffer), buffer)
    return buffer.value


def dialog(owner):
    h = gui.FindWindow("#32770","Save As") or gui.GetForegroundWindow()
    if h and gui.IsWindow(h) and gui.GetWindow(h,4) == owner and gui.GetClassName(h) == '#32770' and pid(h) == pid(owner):
        return h


def pid(h):
    return win32process.GetWindowThreadProcessId(h)[1]


def wait(predicate, message, seconds=12):
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        try:
            result = predicate()
        except pywintypes.error as exc:
            if exc.winerror != 1400:
                raise
            result = None
        if result:
            return result
        time.sleep(.15)
    raise RuntimeError(message)


def focus(owner):
    import win32api
    if gui.GetForegroundWindow()==owner:
        return
    for _ in range(3):
        if not gui.IsWindowEnabled(owner):
            raise RuntimeError("Inspect the modal dialog in InDraw")
        win32api.keybd_event(18,0,0,0)
        try:
            gui.SetForegroundWindow(owner)
        except pywintypes.error:
            pass
        finally:
            win32api.keybd_event(18,0,2,0)
        time.sleep(.35)
        if gui.GetForegroundWindow()==owner:
            return
    raise RuntimeError("Activate InDraw before continuing")


def save(owner, stem, output):
    if output.exists():
        raise FileExistsError(output)
    focus(owner)
    for attempt in range(2):
        if gui.GetForegroundWindow() != owner:
            raise RuntimeError("Save As interrupted by another window")
        win32com.client.Dispatch("WScript.Shell").SendKeys("^+s")
        try:
            h = wait(lambda: dialog(owner), "No InDraw Save As dialog", 8)
            break
        except RuntimeError:
            if attempt:
                raise
    finish_dialog(h, stem, output)


def finish_dialog(h, stem, output):
    if output.exists():
        raise FileExistsError(output)
    time.sleep(.6)
    def controls_ready():
        items = []
        gui.EnumChildWindows(h, lambda child, _: items.append(child), None)
        edits = [c for c in items if gui.GetClassName(c) == "Edit" and gui.GetDlgCtrlID(c) == 1001 and caption(c)]
        if edits and any(gui.GetClassName(c) == "ComboBox" and send(c,326,0,0)>0 for c in items):
            return items, edits[0]
    controls, edit = wait(controls_ready, "Save As controls not ready")
    wait(lambda: caption(edit), "Empty Save As filename")
    allowed = [stem] if isinstance(stem,str) else stem
    if Path(caption(edit)).stem.casefold() not in {s.casefold() for s in allowed}:
        raise RuntimeError("Unexpected active document: " + caption(edit))
    combo = next(c for c in controls if gui.GetClassName(c) == 'ComboBox' and send(c,326,0,0)>0)
    for index in range(send(combo,326,0,0)):
        buf = ctypes.create_unicode_buffer(512)
        send(combo,328,index,buf)
        extension = '.v3000.mol' if output.name.lower().endswith('.v3000.mol') else output.suffix.lower()
        if '*'+extension in re.findall(r'\*[.\w]+',buf.value.lower()):
            send(combo,334,index,0)
            gui.SendMessage(gui.GetParent(combo),273,(1<<16)|gui.GetDlgCtrlID(combo),combo)
            break
    else:
        raise ValueError("Format absent from Save As: "+output.suffix)
    gui.SendMessage(edit,12,0,str(output.resolve()))
    gui.PostMessage(gui.GetDlgItem(h,1),245,0,0)
    wait(lambda: output.is_file() and output.stat().st_size, "Export incomplete: inspect InDraw")


def verify_format(path):
    data = path.read_bytes()
    ext = path.suffix.lower()
    if ext in ('.png','.jpg','.tif'):
        from PIL import Image
        with Image.open(path) as image:
            expected = {'.tif':'TIFF','.png':'PNG','.jpg':'JPEG'}[ext]
            if image.format != expected:
                raise ValueError(f'InDraw wrote {image.format} to {path}; use export_files.py on the native SVG')
            image.verify()
    elif ext in ('.svg','.cdxml'):
        from xml.etree import ElementTree as ET
        if ET.fromstring(data).tag.rsplit('}',1)[-1].lower()!=ext[1:]:
            raise ValueError(f'Unexpected XML root: {path}')
    elif ext=='.int':
        import base64,gzip
        lines=data.splitlines()
        if lines[0]!=b'INDRAW_INT_COMPRESSED' or b'InDrawENDTAG' not in gzip.decompress(base64.b64decode(lines[1])):
            raise ValueError(f'Invalid native drawing: {path}')
    elif ext=='.cdx' and not data.startswith(b'VjCD'):
        raise ValueError(f'Invalid CDX header: {path}')
    elif ext in ('.mol','.sdf') and b'M  END' not in data:
        raise ValueError(f'Incomplete connection table: {path}')


def convert(source, output, formats, style=None, cleanup=False):
    source = Path(source).resolve(strict=True)
    if source.suffix.lower() not in ('.int','.mol','.cdxml'):
        raise ValueError("Input must be INT, CDXML or MOL")
    output = Path(output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    targets = [output/(source.stem+'.'+ext) for ext in formats]
    if any(p.exists() or p.parent != output for p in targets):
        raise ValueError("Choose a fresh output directory")
    scratch = Path(tempfile.mkdtemp(prefix='indraw-'))
    duplicate = scratch/(source.stem+'-'+scratch.name+source.suffix)
    shutil.copyfile(source,duplicate)
    subprocess.Popen([str(executable()),str(duplicate)])
    time.sleep(3.5)
    owner = wait(lambda: gui.FindWindow('Chrome_WidgetWin_1','InDraw'), 'No InDraw editor', 30)
    focus(owner)
    expected = [duplicate.stem]
    if cleanup or style:
        from layout_optimizer import clean, acs
        save(owner,expected,scratch/(duplicate.stem+"-edit.int"))
        expected = [duplicate.stem+"-edit"]
        time.sleep(1)
        if cleanup:
            clean()
            time.sleep(.5)
        if style == "ACS":
            acs()
            time.sleep(.5)
        elif style:
            raise ValueError("Unconfigured style")
    for target in targets:
        save(owner,expected,target)
        expected = list(dict.fromkeys(expected+[source.stem]))
        time.sleep(1.0)
        verify_format(target)
    return targets


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source')
    parser.add_argument('output')
    parser.add_argument('formats',nargs='+',choices='int svg png mol sdf cdx cdxml tif jpg v3000.mol'.split())
    parser.add_argument("--style",choices=["ACS"])
    parser.add_argument("--cleanup",action="store_true")
    args=parser.parse_args()
    print(convert(args.source,args.output,args.formats,args.style,args.cleanup))

