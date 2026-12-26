"""Measures hermes-blood.exe beside the original Hermes on this PC, against the same fake AI service.

python tests/bench/bench.py --original FOLDER --python VENV\\Scripts\\python.exe [--runs 7]
Without --original only hermes-blood.exe is measured. Nothing is written into the original's folder.
"""
import argparse, ctypes, json, os, pathlib, socket, statistics, subprocess, sys, tempfile, time
from ctypes import wintypes as w

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXE = os.environ.get("HERMES_EXE") or str(ROOT / "hermes-blood.exe")
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.CreateJobObjectW.restype = w.HANDLE; k.CreateJobObjectW.argtypes = [w.LPVOID, w.LPCWSTR]
k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]; k.CloseHandle.argtypes = [w.HANDLE]; k.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]
k.QueryInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD, w.LPVOID]


def run(job, argv, env, cwd):
    """Seconds until it has ended, and what it printed. Everything it starts, also what stays in the background, belongs to `job`."""
    start = time.perf_counter()
    p = subprocess.Popen(argv, env=env, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=4)  # suspended
    assert k.AssignProcessToJobObject(job, int(p._handle)), ctypes.get_last_error()
    ctypes.WinDLL("ntdll").NtResumeProcess(w.HANDLE(int(p._handle)))
    out = p.communicate(timeout=120)[0].decode("utf-8", "replace"); took = time.perf_counter() - start
    assert p.returncode == 0, out
    return took, out


def ended(job):
    """The most memory its processes held together, in MB. Ends those that are left."""
    info = (ctypes.c_byte * 144)(); assert k.QueryInformationJobObject(job, 9, info, 144, None), ctypes.get_last_error()
    k.TerminateJobObject(job, 0); k.CloseHandle(job); return int.from_bytes(bytes(info)[136:144], "little") / 1048576


def main():
    a = argparse.ArgumentParser(); a.add_argument("--original"); a.add_argument("--python", default=sys.executable); a.add_argument("--runs", type=int, default=7); a = a.parse_args()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="hermes-bench-")); log = tmp / "log.jsonl"; work = tmp / "work"; work.mkdir()
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    base = {n: v for n, v in os.environ.items() if not n.startswith(("HERMES", "OPENAI", "ANTHROPIC", "PYTHON"))} | {"NO_COLOR": "1"}
    blood = tmp / "blood"; blood.mkdir(); url = f"http://127.0.0.1:{port}/v1"
    (blood / "config.json").write_text(json.dumps({"base_url": url, "model": "bench", "context_tokens": 128000}))
    sides = {"hermes-blood": ([EXE], base | {"HERMES_BLOOD_HOME": str(blood), "HERMES_API_KEY": "k"}, ["--oneshot", "-q", "hi"])}
    if a.original:
        orig = tmp / "orig"; orig.mkdir(); (orig / "config.yaml").write_text(f"model:\n  default: bench\n  provider: custom\n  base_url: {url}\n  api_key: k\n  context_length: 128000\nsecurity:\n  allow_lazy_installs: false\n")
        sides["original"] = ([a.python, str(pathlib.Path(a.original) / "hermes")], base | {"HERMES_HOME": str(orig), "PYTHONPYCACHEPREFIX": str(tmp / "pyc"), "PYTHONPATH": a.original, "PYTHONUTF8": "1", "HERMES_DISABLE_UPDATE_CHECK": "1"}, ["-z", "hi"])
    server = subprocess.Popen([sys.executable, str(ROOT / "tests/e2e/fake_model.py"), str(port), str(log)], stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        for name, (cmd, env, ask) in sides.items():
            for what, args in [("--version", ["--version"]), ("one answer", ask)]:
                # The first run fills caches. The next is the first answer of the day: the original starts its background process then.
                job = k.CreateJobObjectW(None, None); run(job, cmd + args, env, work); ended(job); time.sleep(1)
                job = k.CreateJobObjectW(None, None); first = run(job, cmd + args, env, work)[0]
                log.write_text(""); got = [run(job, cmd + args, env, work) for _ in range(a.runs)]
                times = [g[0] for g in got]
                line = f"{name:13} {what:11} first {first:6.3f} s  then median {statistics.median(times):6.3f} s  ({min(times):.3f} to {max(times):.3f})  peak memory {ended(job):7.1f} MB"
                if args is ask:
                    assert "You said: hi" in got[-1][1], got[-1][1]
                    sent = [len(json.dumps(json.loads(l).get("body", {}))) for l in log.read_text("utf-8").splitlines() if '"messages"' in l]
                    line += f"  requests per run {len(sent) / a.runs:.1f}, largest {max(sent) / 1000:.1f} kB"
                print(line, flush=True)
    finally: server.kill()


main()
