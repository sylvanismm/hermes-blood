"""Fake language server for end-to-end checks. Usage: fake_lsp.py LOGFILE. Every message it gets is a JSON line there.

It indexes for a second after the start, says "content modified" to the first question, and finds everything on the line
that was asked about.
"""
import json, os, sys, threading, time

LOG = sys.argv[1]; files = {}; asked = []; lock = threading.Lock()

def say(**m):
    data = json.dumps({"jsonrpc": "2.0", **m}, ensure_ascii=False).encode()
    with lock: sys.stdout.buffer.write(b"Content-Length: %d\r\n\r\n" % len(data) + data); sys.stdout.buffer.flush()

def index():
    say(method="$/progress", params={"token": "i", "value": {"kind": "begin", "title": "Indexing"}}); time.sleep(1.8)
    say(method="$/progress", params={"token": "i", "value": {"kind": "end"}}); asked.append("indexed")

while True:
    head = b""
    while not head.endswith(b"\r\n\r\n"):
        c = sys.stdin.buffer.read(1)
        if not c: sys.exit()
        head += c
    m = json.loads(sys.stdin.buffer.read(int(head.split(b":")[1]))); method, p = m.get("method"), m.get("params") or {}
    with open(LOG, "a", encoding="utf-8") as f: f.write(json.dumps({"pid": os.getpid(), "cwd": os.getcwd(), "ready": "indexed" in asked, "msg": m}) + "\n")
    if method == "initialize": say(id=m["id"], result={"capabilities": {}}); continue
    if method == "initialized": say(id="cfg", method="workspace/configuration", params={"items": [{}, {}]}); threading.Thread(target=index, daemon=True).start()
    if method == "textDocument/didOpen":
        d = p["textDocument"]; files[d["uri"]] = d["text"]
        # The same address, written another way.
        say(method="textDocument/publishDiagnostics", params={"uri": d["uri"].replace("C:", "c%3A"), "diagnostics": [{"range": {"start": {"line": 1}}, "severity": 2, "message": "unused"}] if "unused" in d["text"] else []})
    if "id" not in m or not method: continue
    if "asked" not in asked: asked.append("asked"); say(id=m["id"], error={"code": -32801, "message": "content modified"}); continue
    uri = p.get("textDocument", {}).get("uri", ""); at = p.get("position"); span = {"start": at, "end": at}; item = p.get("item") or {"name": "caller", "kind": 12, "uri": uri, "selectionRange": span}
    say(id=m["id"], result={
        "textDocument/definition": {"uri": uri, "range": span}, "textDocument/references": [{"uri": uri, "range": span}, {"uri": "file:///C:/Windows/x.go", "range": span}], "textDocument/implementation": [],
        "textDocument/hover": {"contents": {"kind": "markdown", "value": "func add(a int) int"}}, "textDocument/documentSymbol": [{"name": "add", "kind": 12, "selectionRange": {"start": {"line": 1}}}],
        "workspace/symbol": [{"name": "add", "kind": 12, "location": {"uri": next(iter(files), ""), "range": {"start": {"line": 1}}}}], "textDocument/prepareCallHierarchy": [item],
        "callHierarchy/incomingCalls": [{"from": item}], "callHierarchy/outgoingCalls": [{"to": {**item, "name": "callee"}}]}.get(method))
