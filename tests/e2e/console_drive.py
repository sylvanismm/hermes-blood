"""Drive a console program through a Windows pseudo-console, the way Windows Terminal does.

Usage: console_drive.py EXE [ARGS...] -- STEP...
Steps: "wait:SECONDS", "type:TEXT" (then Enter), "key:TEXT" (no Enter), "ctrlc" (the real key), "close" (the window).
DRIVE_COLUMNS sets the width of the window (120), DRIVE_ROWS its height (60).
Prints everything the program drew, with escapes shown as \\e, then "[exit CODE]" ("running" if it had to be killed).
"""
import ctypes as C, os, re, subprocess, sys, threading, time
from ctypes import wintypes as W

k = C.WinDLL("kernel32", use_last_error=True)


class SI(C.Structure):
    _fields_ = [("cb", W.DWORD), ("r1", W.LPWSTR), ("desk", W.LPWSTR), ("title", W.LPWSTR)] + [(f"d{i}", W.DWORD) for i in range(8)] + [
        ("show", W.WORD), ("cbr2", W.WORD), ("r2", C.c_void_p), ("i", W.HANDLE), ("o", W.HANDLE), ("e", W.HANDLE), ("attrs", C.c_void_p)]


class PI(C.Structure):
    _fields_ = [("proc", W.HANDLE), ("thread", W.HANDLE), ("pid", W.DWORD), ("tid", W.DWORD)]


k.CreatePseudoConsole.argtypes = [W._COORD, W.HANDLE, W.HANDLE, W.DWORD, C.POINTER(W.HANDLE)]
k.ClosePseudoConsole.argtypes = [W.HANDLE]
k.UpdateProcThreadAttribute.argtypes = [C.c_void_p, W.DWORD, C.c_size_t, C.c_void_p, C.c_size_t, C.c_void_p, C.c_void_p]
k.CreateProcessW.argtypes = [W.LPCWSTR, W.LPWSTR, C.c_void_p, C.c_void_p, W.BOOL, W.DWORD, C.c_void_p, W.LPCWSTR, C.c_void_p, C.POINTER(PI)]


def check(ok):
    if not ok: raise C.WinError(C.get_last_error())


def pipe():
    r, w = W.HANDLE(), W.HANDLE()
    check(k.CreatePipe(C.byref(r), C.byref(w), None, 0))
    return r, w


cut = sys.argv.index("--")
in_r, in_w = pipe(); out_r, out_w = pipe(); pc = W.HANDLE()
assert k.CreatePseudoConsole(W._COORD(int(os.environ.get("DRIVE_COLUMNS", 120)), int(os.environ.get("DRIVE_ROWS", 60))), in_r, out_w, 0, C.byref(pc)) == 0
size = C.c_size_t(); k.InitializeProcThreadAttributeList(None, 1, 0, C.byref(size))
attrs = C.create_string_buffer(size.value)
check(k.InitializeProcThreadAttributeList(attrs, 1, 0, C.byref(size)))
check(k.UpdateProcThreadAttribute(attrs, 0, 0x20016, pc, C.sizeof(W.HANDLE), None, None))
si = SI(); si.cb = C.sizeof(SI); si.attrs = C.addressof(attrs); si.d7 = 0x100  # no inherited std handles
pi = PI()
check(k.CreateProcessW(None, C.create_unicode_buffer(subprocess.list2cmdline(sys.argv[1:cut])), None, None, False, 0x80000, None, None, C.byref(si), C.byref(pi)))
k.CloseHandle(in_r); k.CloseHandle(out_w)

drawn = []
def drain():
    buf = C.create_string_buffer(65536); n = W.DWORD()
    while k.ReadFile(out_r, buf, 65536, C.byref(n), None) and n.value:
        drawn.append(buf.raw[:n.value])
t = threading.Thread(target=drain, daemon=True); t.start()


def send(s):
    b = s.encode(); check(k.WriteFile(in_w, b, len(b), C.byref(W.DWORD()), None))


time.sleep(0.6)
for step in sys.argv[cut + 1:]:
    op, _, arg = step.partition(":")
    if op == "wait": time.sleep(float(arg))
    elif op == "ctrlc": send("\x03")
    elif op == "close": threading.Thread(target=k.ClosePseudoConsole, args=(pc,), daemon=True).start(); time.sleep(2)
    elif op == "key": send(arg)
    # So many keys at once are a paste, and that never sends itself: Enter comes by itself, as from a person.
    elif op == "type": send(arg); time.sleep(0.2 if len(arg) > 50 else 0); send("\r"); time.sleep(0.4)
code = W.DWORD(); k.WaitForSingleObject(pi.proc, 300); k.GetExitCodeProcess(pi.proc, C.byref(code))
running = code.value == 259
if running: k.TerminateProcess(pi.proc, 1)
if "close" not in sys.argv: threading.Thread(target=k.ClosePseudoConsole, args=(pc,), daemon=True).start()
t.join(3)
text = b"".join(drawn).decode("utf-8", "replace")
text = re.sub(r"\x1b\](?!9;4)[^\x07]*\x07|\x1b\[\?\d+[hl]", "", text).replace("\r", "").replace("\x1b", "\\e")
sys.stdout.buffer.write((text + f"\n[exit {'running' if running else code.value}]\n").encode()); sys.stdout.flush(); os._exit(0)
