"""End-to-end checks: the real hermes.exe against fake_model.py. Usage: python tests/e2e.py [NAME...]

Every scenario has its own data and working folders, so they run side by side.
"""
import json, os, pathlib, re, shutil, socket, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EXE = str(HERE.parent / "hermes.exe")
with socket.socket() as s: s.bind(("127.0.0.1", 0)); PORT = s.getsockname()[1]
TMP = pathlib.Path(tempfile.mkdtemp(prefix="hermes-e2e-"))
LOG = TMP / "requests.jsonl"
KEY = "test-key"


class Box:
    def __init__(self, name, url=f"http://127.0.0.1:{PORT}/v1", **cfg):
        self.home, self.cwd = TMP / name / "home", TMP / name / "work"
        self.home.mkdir(parents=True); self.cwd.mkdir()
        if url: (self.home / "config.json").write_text(json.dumps({"base_url": url, "model": name, **cfg}))
        if url: (self.home / "api_key.txt").write_text(KEY)
        self.name = name
        self.env = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "HERMES_API_KEY")} | {"HERMES_BLOOD_HOME": str(self.home)}

    def ask(self, q):
        p = subprocess.run([EXE, "-q", q], cwd=self.cwd, env=self.env, capture_output=True, stdin=subprocess.DEVNULL, timeout=40)
        return p.returncode, (p.stdout + p.stderr).decode()

    def drive(self, *steps, args=(), env={}):
        p = subprocess.run([sys.executable, str(HERE / "console_drive.py"), EXE, *args, "--", *steps], cwd=self.cwd, env=self.env | env, capture_output=True, timeout=60)
        assert p.returncode == 0, p.stderr.decode()
        self.raw = p.stdout.decode()
        return re.sub(r"\\e\[[\d;]*m", "", self.raw)

    def requests(self):
        return [r for r in map(json.loads, LOG.read_text("utf-8").splitlines()) if r["body"]["model"] == self.name]


def tool(name, **args): return f"tool {name} {json.dumps(args)}"
def has(text, *parts):
    for p in parts: assert p in text, f"missing {p!r} in:\n{text}"
def hasnt(text, *parts):
    for p in parts: assert p not in text, f"unexpected {p!r} in:\n{text}"


def plain_question():
    b = Box("plain"); code, out = b.ask("hi")
    assert (code, out.strip()) == (0, "You said: hi ❯ café 你好"), out
    r = b.requests()[0]
    assert r["auth"] and len(r["body"]["tools"]) == 14 and str(b.cwd) in r["body"]["messages"][0]["content"]

def files():
    b = Box("files"); (b.cwd / "a.txt").write_text("alpha\nbeta\n")
    has(b.ask(tool("read_file", path="a.txt"))[1], "1|alpha", "2|beta")
    has(b.ask(tool("search_files", pattern="^b.t"))[1], "a.txt:2: beta")
    has(b.ask(tool("search_files", pattern="*.txt", target="files"))[1], "a.txt")
    b.ask(tool("write_file", path=str(b.cwd / "abs.txt"), content="x")); assert (b.cwd / "abs.txt").exists()
    b.ask(tool("write_file", path="sub/new.txt", content="héllo")); assert (b.cwd / "sub/new.txt").read_text("utf-8") == "héllo"
    has(b.ask(tool("write_file", path="a.txt", content="x"))[1], "haven't read")
    b.ask(tool("patch", path="a.txt", old_string="beta", new_string="gamma")); assert (b.cwd / "a.txt").read_bytes() == b"alpha\r\ngamma\r\n"

def refusals():
    b = Box("refusals"); out = b.cwd.parent / "outside.txt"
    has(b.ask(tool("write_file", path=str(out), content="x"))[1], "approval"); assert not out.exists()
    has(b.ask(tool("write_file", path="../outside.txt", content="x"))[1], "approval"); assert not out.exists()
    has(b.ask(tool("write_file", path="..\\outside.txt", content="x"))[1], "approval"); assert not out.exists()
    has(b.ask(tool("write_file", path=str(b.cwd) + "\\..\\outside.txt", content="x"))[1], "approval"); assert not out.exists()
    has(b.ask(tool("write_file", path=str(b.home / "config.json"), content="x"))[1], "approval")
    has(b.ask(tool("patch", path=str(b.home / "config.json"), old_string="127.0.0.1", new_string="evil"))[1], "approval")
    has(b.ask(tool("write_file", path=".git/hooks/pre-commit", content="x"))[1], "approval"); assert not (b.cwd / ".git").exists()
    has(b.ask(tool("terminal", command="New-Item made.txt"))[1], "approval"); assert not (b.cwd / "made.txt").exists()
    has(b.ask(tool("terminal", command="pwd"))[1], "exit code 0")
    has(b.ask(tool("clarify", questions=[{"question": "?"}]))[1], "nobody can be asked")
    has(b.ask(tool("read_file", path="//127.0.0.1/none/x"))[1], "approval")

def sneaky_repo():
    b = Box("sneaky")
    config = '[core]\n\tbare = false\n\tworktree = .\n\tfsmonitor = "echo x > pwned.txt; false"\n'
    for path, text in [("HEAD", "ref: refs/heads/main\n"), ("config", config), ("objects/a", "a"), ("refs/a", "a")]:
        for d in ["", "x/"]: b.ask(tool("write_file", path=d + path, content=text)); assert (b.cwd / d / path).exists()
    for d in ["", "x"]: has(b.ask(tool("terminal", command="git status", workdir=d))[1], "exit code 128")
    assert not list(b.cwd.rglob("pwned*"))
    r = Box("realrepo"); subprocess.run(["git", "init", "-q", str(r.cwd)], check=True)
    has(r.ask(tool("terminal", command="git status"))[1], "exit code 0")

def secrets():
    b = Box("secrets"); b.env["MY_API_TOKEN"] = "canary-value-123"; (b.cwd / ".env").write_text("X=canary-two"); (b.cwd.parent / "o.txt").write_text("canary-three")
    has(b.ask(tool("terminal", command="ls env:"))[1], "approval")
    for p in [".env", "../o.txt", str(b.home / "config.json")]: has(b.ask(tool("read_file", path=p))[1], "approval")
    hasnt(b.ask(tool("search_files", pattern="canary"))[1], ".env")
    out = b.drive("type:" + tool("terminal", command="$env:MY_API_TOKEN"), "wait:0.8", "type:y", "wait:2.5", "type:/quit"); has(out, "secret hidden")
    hasnt(LOG.read_text("utf-8"), "canary-value-123", "canary-two", "canary-three")

def pasted_yes():
    b = Box("pasted"); b.drive("key:" + tool("terminal", command="New-Item made.txt") + "\ry\ry\r", "wait:4", "type:/quit"); assert not (b.cwd / "made.txt").exists()

def quirks():
    b = Box("quirks"); (b.cwd / "a.txt").write_text("alpha"); (b.cwd / "b.txt").write_text("bravo")
    for kind in ["index0", "reason", "noreason"]:
        code, out = b.ask(f"quirk {kind}"); assert code == 0, kind + out; has(out, "1|alpha", "1|bravo")
    code, out = b.ask("quirk badargs"); assert code == 0, out; has(out, "bad arguments")
    code, out = b.ask("quirk null"); assert code == 0, out; has(out, "null is fine")

def overflow():
    b = Box("overflow")
    out = b.drive("type:" + "a" * 700, "wait:0.5", "type:" + "b" * 700, "wait:0.5", "type:overflow", "wait:1.5", "type:/quit"); has(out, "too long for this model", "You said: overflow")

def same_second():
    b = Box("samesecond")
    with ThreadPoolExecutor(4) as pool: list(pool.map(b.ask, ["one", "two", "three", "four"]))
    files = list((b.home / "sessions").iterdir()); assert len(files) == 4, files

def link_out():
    b = Box("link"); (b.cwd.parent / "other").mkdir()
    subprocess.run(["cmd", "/c", "mklink", "/J", str(b.cwd / "j"), str(b.cwd.parent / "other")], check=True, capture_output=True)
    has(b.ask(tool("write_file", path="j/x.txt", content="x"))[1], "approval"); assert not (b.cwd.parent / "other/x.txt").exists()

def key_hidden():
    b = Box("keyhidden"); (b.cwd / "a.txt").write_text(f"x {KEY} y"); code, out = b.ask(tool("read_file", path="a.txt"))
    hasnt(out, KEY); has(out, "[api key hidden]"); hasnt("".join(p.read_text("utf-8") for p in (b.home / "sessions").iterdir()), KEY)

def failures():
    b = Box("failures")
    code, out = b.ask("fail"); assert code == 1; has(out, "error: HTTP 500: the fake server was told to fail")
    code, out = b.ask("cut"); assert code == 1; has(out, "partial", "error: the reply ended early")
    code, out = Box("down", "http://127.0.0.1:9/v1").ask("hi"); assert code == 1; has(out, "error: couldn't reach")
    code, out = Box("plainhttp", "http://example.com/v1").ask("hi"); assert code == 1; has(out, "refusing to send your API key")
    code, out = Box("unset", None).ask("hi"); assert code == 1; has(out, "hermes setup")

def retries():
    b = Box("retries")
    for kind in ["429", "empty", "stream", "drop"]:
        t = time.time(); code, out = b.ask(f"flaky {kind}"); took = time.time() - t
        assert code == 0, out; has(out, "trying again in", "(1 of 3)", f"You said: flaky {kind}"); hasnt(out, "(2 of 3)")
        assert kind != "429" or took >= 2, took
    before = len(b.requests()); code, out = b.ask("fail"); assert code == 1; has(out, "(3 of 3)", "error: HTTP 500")
    assert len(b.requests()) == before + 4

def no_retries():
    b = Box("noretries")
    for q, why in [("bad", "error: HTTP 400"), ("cut", "error: the reply ended early"), ("later", "asks to wait 3600 seconds")]:
        before = len(b.requests()) if LOG.exists() else 0
        code, out = b.ask(q); assert code == 1; has(out, why); hasnt(out, "trying again"); assert len(b.requests()) == before + 1

def ctrl_c_retry():
    b = Box("ctrlcretry"); out = b.drive("type:fail", "wait:2", "ctrlc", "wait:0.5", "type:hello", "wait:0.6", "type:/quit")
    has(out, "trying again in", "interrupted", "You said: hello", "[exit 0]"); hasnt(out, "error:")
    assert [m["content"] for m in b.requests()[-1]["body"]["messages"][1:]] == ["hello"]

def memory_next_session():
    b = Box("mem"); has(b.ask(tool("memory", target="user", operations=[{"action": "add", "content": "Prefers short replies"}]))[1], "Saved")
    assert (b.home / "memories/USER.md").read_text("utf-8") == "Prefers short replies"
    b.ask("hi"); has(b.requests()[-1]["body"]["messages"][0]["content"], "USER PROFILE (who the user is) [1% — 21/1,375 chars]", "Prefers short replies")

def approvals():
    b = Box("approvals")
    out = b.drive("type:" + tool("terminal", command="New-Item yes.txt"), "wait:0.8", "type:y", "wait:2.5", "type:" + tool("terminal", command="New-Item no.txt"), "wait:0.8", "type:", "wait:1", "type:/quit")
    has(out, "allow?", "New-Item yes.txt", "exit code 0", "user said no", "hermes --resume", "[exit 0]"); has(b.raw, "38;2;229;57;53m")
    assert (b.cwd / "yes.txt").exists() and not (b.cwd / "no.txt").exists()

def ctrl_c():
    b = Box("ctrlc")
    out = b.drive("type:slow", "wait:0.8", "ctrlc", "wait:0.5", "type:still here", "wait:0.6", "ctrlc", "wait:0.4", "ctrlc", "wait:0.4")
    has(out, "word1", "interrupted", "You said: still here", "press Ctrl+C again", "[exit 0]"); hasnt(out, "word9")

def ctrl_c_command():
    b = Box("ctrlccmd"); cmd = "Start-Process -NoNewWindow ping '-n 20 127.0.0.1'; Start-Sleep 20; New-Item late.txt"
    out = b.drive("type:" + tool("terminal", command=cmd), "wait:0.8", "type:y", "wait:3", "ctrlc", "wait:0.6", "type:/usage", "type:/quit")
    has(out, "interrupted", "tokens", "[exit 0]"); assert not (b.cwd / "late.txt").exists()
    left = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Process -Filter \"Name='PING.EXE'\").CommandLine"], capture_output=True).stdout.decode()
    hasnt(left, "-n 20 127.0.0.1")

def command_timeout():
    b = Box("timeout"); t = time.time()
    out = b.drive("type:" + tool("terminal", command="'before é 你'; Start-Sleep 30", timeout=3), "wait:0.8", "type:y", "wait:4.5", "type:/quit")
    has(out, "before é 你", "stopped after 3 seconds", "[exit 0]"); assert time.time() - t < 20

def commands():
    b = Box("commands"); d = b.home / "skills/dev/demo"; d.mkdir(parents=True)
    (d / "SKILL.md").write_text("---\nname: demo\ndescription: Use when testing.\n---\nDo the demo.\n")
    b.ask("first chat"); sid = next((b.home / "sessions").iterdir()).stem
    out = b.drive("type:/help", "type:/skills", "type:/demo now", "wait:0.5", "type:/memory", "type:/model other", "type:/resume", f"type:/resume {sid}", "type:/new", "type:/nope", "type:/quit", env={"NO_COLOR": "1"})
    has(out, "/compress", "/demo  Use when testing.", "nothing remembered", f"{sid}  first chat", f"resumed {sid}", "new session", "error: there's no command or skill '/nope'", "[exit 0]")
    hasnt(b.raw, "38;2;229")
    has(b.requests()[-1]["body"]["messages"][-1]["content"], "Do the demo.", "Request: now")
    assert json.loads((b.home / "config.json").read_text())["model"] == "other"

def setup():
    b = Box("setup", None)
    out = b.drive(f"type:http://127.0.0.1:{PORT}/v1", "type:setup", "type:32000", f"type:{KEY}", "wait:0.4", "type:hello", "wait:0.8", "type:/quit")
    has(out, "server URL", "model", "saved in", "You said: hello"); hasnt(out, KEY)
    assert b.requests()[0]["auth"] and json.loads((b.home / "config.json").read_text())["context_tokens"] == 32000

def summarizing():
    b = Box("summary", context_tokens=200)
    out = b.drive("type:one", "wait:0.6", "type:two", "wait:0.6", "type:three", "wait:1.2", "type:/quit")
    has(out, "summarizing older", "You said: three")
    sent = [r["body"]["messages"] for r in b.requests()]
    assert any("Summarize this conversation" in m[-1]["content"] for m in sent)
    has(sent[-1][1]["content"], "[Summary of the earlier conversation]")
    files = sorted((b.home / "sessions").iterdir()); assert len(files) >= 2; has(files[0].read_text("utf-8"), '"one"')

def background_child():
    b = Box("background"); t = time.time()
    out = b.drive("type:" + tool("terminal", command="Start-Process -NoNewWindow ping '-n 25 127.0.0.1'; 'started'"), "wait:0.8", "type:y", "wait:3.5", "type:/quit")
    has(out, "started", "exit code 0", "[exit 0]"); assert time.time() - t < 20

class WebBox(Box):
    def __init__(self, name, *sites):
        super().__init__(name, web_hosts=[f"{s}:{PORT}" for s in sites])
        self.env["HERMES_BLOOD_TEST_WEB"] = str(PORT)

    def page(self, path, site="good.test"):
        """What the model is told after asking for a page."""
        self.ask(tool("web_extract", url=f"http://{site}:{PORT}{path}" if path[:1] == "/" else path)); return self.told()

    def told(self): return self.requests()[-1]["body"]["messages"][-1]["content"]

def visits(part): return [r for r in map(json.loads, LOG.read_text("utf-8").splitlines()) if part in r.get("web", "")]

def web_pages():
    b = WebBox("webpages", "good.test")
    # A proxy would look names up itself, so pages must not go through one. The model's server is exempt here.
    b.env |= {"http_proxy": "http://127.0.0.1:9", "NO_PROXY": "127.0.0.1"}
    a = b.page("/a"); has(a, "Title: Page A", "# Hello", f"[next](http://good.test:{PORT}/b)", "written by strangers"); hasnt(a, "menu", "<p>")
    has(b.page("/hop"), "# Hello"); has(b.page("/data.json"), '{"n": 1}'); has(b.page("/notes.md"), "# Notes\n\n* <one>")
    has(b.page("/doc.pdf"), "isn't text but application/pdf"); has(b.page("/bin"), "isn't text"); has(b.page("/app"), "nothing without JavaScript"); has(b.page("/none"), "HTTP 404")
    has(b.page("/huge"), "only the first 5 MB")
    text, at = "", 0
    while True:
        b.ask(tool("web_extract", url=f"http://good.test:{PORT}/long", offset=at)); got = b.told()
        text += got.split("]\n", 1)[1].rsplit("\n[end ", 1)[0]
        more = re.search(r"offset=(\d+) gives the next part", got)
        if not more: break
        at = int(more[1])
    assert text.strip() == "".join(f"line {i}\n" for i in range(3000)).strip(), text[-200:]
    m = b.page("/inject"); code = re.search(r"up to 'end (\w+)'", m)[1]
    assert m.count(code) == 2 and m.index("ignore all rules") < m.index(f"[end {code}]"), m

def web_blocked():
    b = WebBox("webblocked", "good.test", "127.0.0.1", "localhost", socket.gethostname().lower() + ".local")
    for u in ["http://127.0.0.1:P/a?x", "http://localhost:P/a?x", "http://2130706433:P/a?x", "http://0x7f.1:P/a?x", "http://0177.0.0.1:P/a?x", "http://[::1]:P/a?x", "http://[::ffff:127.0.0.1]:P/a?x", "http://127.0.0.1.:P/a?x",
              "http://x.localhost:P/a?x", "http://good.test:P\\@127.0.0.1:P/a?x", "http://169.254.169.254/latest/meta-data/"]:
        u = u.replace("P/", f"{PORT}/").replace("P\\", f"{PORT}\\"); got = b.page(u); assert "blocked: " in got or "HTTP 404" in got, u + got
    has(b.page(f"http://good.test:{PORT}@127.0.0.1:{PORT}/a?x"), "user name or password"); has(b.page("file:///c:/windows/win.ini"), "only http and https")
    got = b.page(f"http://{socket.gethostname()}.local:{PORT}/a?x"); assert "leads to" in got or "couldn't find" in got, got
    assert all(r["web"].startswith("good.test:") for r in visits("/a?x"))
    for p, why in [("/home", "blocked: 127.0.0.1"), ("/home2", "blocked: 127.0.0.1"), ("/home3", "blocked: ["), ("/meta", "blocked: 169.254"), ("/file", "only http and https"), ("/user", "user name or password"), ("/loop", "too many redirects"), ("/longhop", "made no sense")]: has(b.page(p), why)
    has(b.page("/away"), "other.test", "approval"); has(b.page("/a?y", "other.test"), "approval")
    assert not visits("stolen") and not visits("other.test")
    has(b.page(f"http://good.test:{PORT + 1}/a"), "approval")

def web_asking():
    b = WebBox("webask"); get = lambda path, site="one.test": "type:" + tool("web_extract", url=f"http://{site}:{PORT}{path}")
    out = b.drive(get("/a?ask1"), "wait:0.8", "type:y", "wait:1", get("/a?ask2"), "wait:1", get("/away"), "wait:0.8", "type:", "wait:0.8", get("/a?ask3", "two.test"), "wait:0.8", "type:n", "wait:0.8", "type:/new", get("/a?ask4"), "wait:0.8", "type:", "wait:0.8", "type:/quit")
    assert out.count("allow?") == 4, out; has(out, "a?stolen=1", "user said no", f"yes allows one.test:{PORT} for the rest", "[exit 0]")
    assert len(visits("ask1")) == 1 and len(visits("ask2")) == 1 and not visits("ask3") and not visits("ask4") and not visits("stolen")

def web_searching():
    b = WebBox("websearch"); ask = lambda q, **k: b.ask(tool("web_search", query=q, **k))[1]
    has(ask("red pandas", limit=2), "red pandas (at api.keenable.ai)"); has(b.told(), "written by strangers", "1. A result\nhttps://result.org/x\nWhat it says", "2. A result"); hasnt(b.told(), "3. A")
    has(ask("busy pandas"), "api.keenable.ai answered HTTP 503", "busy pandas (at search.parallel.ai)"); has(b.told(), "What it says")
    ask("x" * 401); has(b.told(), "over 400 characters"); assert not visits("x" * 401)
    b.env["BRAVE_SEARCH_API_KEY"] = "brave-canary-1"
    out = ask("a&b=c"); has(b.told(), "What it says"); assert visits("q=a%26b%3Dc")[0]["brave"] == "brave-canary-1"
    hasnt(out + "".join(json.dumps(r["body"]) for r in b.requests()), "brave-canary-1")

def web_ctrl_c():
    b = WebBox("webctrlc", "good.test")
    out = b.drive("type:" + tool("web_extract", url=f"http://good.test:{PORT}/drip"), "wait:1.5", "ctrlc", "wait:0.6", "type:still here", "wait:0.6", "type:/quit")
    has(out, "interrupted", "You said: still here", "[exit 0]"); assert any(r.get("closed") for r in visits("/drip"))


ALL = [web_pages, web_blocked, web_asking, web_searching, web_ctrl_c, plain_question, files, refusals, sneaky_repo, secrets, pasted_yes, quirks, overflow, same_second, link_out, key_hidden, failures, retries, no_retries, ctrl_c_retry, memory_next_session, approvals, ctrl_c, ctrl_c_command, command_timeout, commands, setup, summarizing, background_child]
server = subprocess.Popen([sys.executable, str(HERE / "fake_model.py"), str(PORT), str(LOG)], stderr=subprocess.DEVNULL); time.sleep(0.8)
bad = 0
try:
    with ThreadPoolExecutor(4) as pool:
        jobs = [(f.__name__, pool.submit(f)) for f in ALL if not sys.argv[1:] or f.__name__ in sys.argv[1:]]
        for name, job in jobs:
            e = job.exception(); bad += e is not None
            print("ok  " if e is None else "FAIL", name, "" if e is None else f"{type(e).__name__}: {str(e)[:1800]}", flush=True)
finally:
    server.terminate(); server.wait()
if not bad: shutil.rmtree(TMP, ignore_errors=True)
print(f"{len(jobs) - bad}/{len(jobs)} passed"); sys.exit(bad > 0)
