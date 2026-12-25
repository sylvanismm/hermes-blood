"""Stand-ins for the chat apps that aren't plain web pages: mail over IMAP and SMTP, IRC, SimpleX, and the programs buzz, raft and node.

Each server runs in a thread of e2e.py. `heard` is what hermes-blood sent there; `say` puts in what the user wrote.
"""
import base64, hashlib, json, pathlib, socket, sys, threading, time


class Server:
    def __init__(self):
        self.heard, self.waiting = [], []; self.door = socket.create_server(("127.0.0.1", 0)); self.port = self.door.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()
    def serve(self):
        while True: threading.Thread(target=self.guard, args=(self.door.accept()[0],), daemon=True).start()
    def guard(self, c):
        try: self.talk(c)
        except OSError: pass
        finally: c.close()


class Mail(Server):
    """Letters of the user go in with `say`. IMAP and SMTP on one port: SMTP clients wait for the greeting, and both take this one."""
    def __init__(self): self.letters = [b"From: kim@example.org\r\n\r\nold news"]; super().__init__(); self.smtp = Smtp(self)
    def say(self, text, auth="mx.test; dmarc=pass header.from=example.org", who="Kim <kim@example.org>", more=""):
        self.letters.append(f"Authentication-Results: {auth}\r\nFrom: {who}\r\n{more}Content-Type: text/plain; charset=utf-8\r\nContent-Transfer-Encoding: base64\r\n\r\n{base64.b64encode(text.encode()).decode()}\r\n".encode())
    def talk(self, c):
        f = c.makefile("rwb"); put = lambda b: (f.write(b + b"\r\n"), f.flush()); put(b"* OK ready")
        for l in f:
            tag, _, ask = l.strip().partition(b" "); up = ask.upper()
            if up.startswith(b"CAPABILITY"): put(b"* CAPABILITY IMAP4rev1 LOGINDISABLED AUTH=PLAIN SASL-IR")
            elif up.startswith(b"AUTHENTICATE"): self.login = base64.b64decode(ask.split()[2])
            elif up.startswith(b"STATUS"): put(b"* STATUS INBOX (UIDNEXT %d)" % (len(self.letters) + 1))
            elif up.startswith(b"UID SEARCH"): start = int(ask.split(b"UID ")[2].split(b":")[0]); n = len(self.letters); put(b"* SEARCH " + b" ".join(b"%d" % i for i in (range(start, n + 1) if start <= n else [n])))
            elif up.startswith(b"UID FETCH"): i = int(ask.split()[2]); b = self.letters[i - 1]; put(b"* %d FETCH (UID %d BODY[] {%d}" % (i, i, len(b))); f.write(b + b")\r\n")
            put(tag + b" OK done")


class Smtp(Server):
    def __init__(self, mail): self.mail = mail; super().__init__()
    def talk(self, c):
        f = c.makefile("rwb"); put = lambda b: (f.write(b + b"\r\n"), f.flush()); put(b"220 hi")
        while l := f.readline().strip().upper():
            if l.startswith(b"EHLO"): put(b"250-hi\r\n250 AUTH PLAIN")
            elif l.startswith(b"AUTH PLAIN"):
                if l == b"AUTH PLAIN": put(b"334 "); f.readline()
                put(b"235 ok")
            elif l == b"DATA":
                put(b"354 go"); body = b""
                while (x := f.readline()) != b".\r\n": body += x
                self.mail.heard.append(base64.b64decode(body.split(b"\r\n\r\n", 1)[1]).decode()); put(b"250 ok")
            else: put(b"250 ok")


class Irc(Server):
    """A server where `kim` is logged in, and someone else took a nick that looks alike."""
    def say(self, text, nick="kim_", account="kim"): self.waiting.append(f"@time=x;account={account} :{nick}!u@h PRIVMSG hbot :{text}" if account else f":{nick}!u@h PRIVMSG hbot :{text}")
    def talk(self, c):
        c.settimeout(0.05); put = lambda s: c.sendall((s + "\r\n").encode()); buf = b""; asked = False
        while True:
            try:
                got = c.recv(9999)
                if not got: return
                buf += got
            except TimeoutError: pass
            while b"\r\n" in buf:
                l, _, buf = buf.partition(b"\r\n"); l = l.decode(); p = l.split()
                if l.startswith("CAP REQ"): put(":s CAP * ACK :account-tag")
                elif l == "CAP END": put(":s 001 hbot :welcome"); put("PING :are you there")
                elif l.startswith("PONG"): assert "are you there" in l; asked = True
                elif p[0] == "WHOIS": (put(f":s 330 hbot {p[1]} kim :is logged in as") if p[1] in ("kim", "kim_") else None); put(f":s 318 hbot {p[1]} :End")
                elif p[0] == "PRIVMSG": self.heard.append(l)
            # The test's own words go to the line that stays, not to one that only sends.
            if asked and self.waiting and any("listening" in h for h in self.heard): put(self.waiting.pop(0))


class SimpleX(Server):
    def say(self, text, id=4): self.waiting.append({"resp": {"type": "newChatItems", "chatItems": [{"chatInfo": {"type": "direct", "contact": {"contactId": id}}, "chatItem": {"chatDir": {"type": "directRcv"}, "content": {"type": "rcvMsgContent", "msgContent": {"type": "text", "text": text}}}}]}})
    def talk(self, c):
        head = b""
        while b"\r\n\r\n" not in head: head += c.recv(9999)
        key = next(l.split(b":")[1].strip() for l in head.split(b"\r\n") if l.lower().startswith(b"sec-websocket-key"))
        c.sendall(b"HTTP/1.1 101 x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + base64.b64encode(hashlib.sha1(key + b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11").digest()) + b"\r\n\r\n"); c.settimeout(0.05); buf = b""
        def put(x): b = json.dumps(x).encode(); c.sendall((b"\x81" + bytes([len(b)]) if len(b) < 126 else b"\x81\x7e" + len(b).to_bytes(2, "big")) + b)
        while True:
            try:
                got = c.recv(99999)
                if not got: return
                buf += got
            except TimeoutError: pass
            while len(buf) > 6:
                n, at = buf[1] & 127, 2
                if n == 126: n, at = int.from_bytes(buf[2:4], "big"), 4
                if len(buf) < at + 4 + n: break
                op, mask, data = buf[0] & 15, buf[at:at + 4], buf[at + 4:at + 4 + n]; buf = buf[at + 4 + n:]
                if op == 8: return
                if op != 1: continue
                x = json.loads(bytes(b ^ mask[i % 4] for i, b in enumerate(data))); cmd = x["cmd"]; assert cmd.startswith("/_send @4 json "), cmd
                self.heard.append(json.loads(cmd[15:])[0]["msgContent"]["text"]); put({"corrId": x["corrId"], "resp": {"type": "newChatItems", "chatItems": []}})
            if self.waiting and self.heard: put(self.waiting.pop(0))


# The WhatsApp bridge and Photon's, as far as hermes-blood uses them. Both keep what's sent in sent.txt and read said.txt.
BRIDGE = """import http from 'node:http'; import fs from 'node:fs';
const whatsapp = process.argv.includes('--port'), port = whatsapp ? +process.argv[process.argv.indexOf('--port') + 1] : +process.env.PHOTON_SIDECAR_PORT;
const pass = whatsapp ? 'Bearer ' + process.env.HERMES_WHATSAPP_BRIDGE_TOKEN : process.env.PHOTON_SIDECAR_TOKEN; let at = 0;
const news = () => { const all = fs.existsSync('said.txt') ? fs.readFileSync('said.txt', 'utf8').split('\\n').filter(Boolean) : []; const out = all.slice(at); at = all.length; return out; };
http.createServer((q, r) => {
  if ((whatsapp ? q.headers.authorization : q.headers['x-hermes-sidecar-token']) !== pass) { r.statusCode = 401; return r.end(); }
  if (q.url === '/health') return r.end('{"status":"connected"}');
  if (q.url === '/messages') return r.end('[' + [...news(), '{"event":"decrypt_health"}'].join(',') + ']');
  if (q.url === '/inbound') { r.flushHeaders(); setInterval(() => news().forEach(l => r.write(l + '\\n')), 100); return; }
  let b = ''; q.on('data', d => b += d); q.on('end', () => { if (q.url === '/send') fs.appendFileSync('sent.txt', b + '\\n'); r.end('{"ok":true}'); });
}).listen(port, '127.0.0.1'); console.log('up');
"""


def program(argv):
    """buzz and raft, called through a .cmd file next to their data."""
    here, name, *rest = argv; here = pathlib.Path(here)
    import os
    if name == "buzz":
        assert os.environ["BUZZ_PRIVATE_KEY"] == "buzz-canary" and rest[2:4] == ["--channel", "chan"]
        if rest[1] == "get": print((here / "buzz.json").read_text("utf-8"))
        else:
            with open(here / "buzz-sent.txt", "a", encoding="utf-8") as f: f.write(sys.stdin.buffer.read().decode() + "\n")
    elif "bridge" in rest:
        import urllib.request
        assert rest[:4] == ["--profile", "work", "agent", "bridge"]; url = rest[rest.index("--wake-channel-endpoint") + 1]
        while not (here / "wake").exists(): time.sleep(0.1)
        ask = lambda token: urllib.request.urlopen(urllib.request.Request(url, data=b"{}", headers={"x-raft-bridge-token": token})).status
        try: ask("wrong"); (here / "raft-bad").touch()
        except urllib.error.HTTPError: pass
        (here / "raft-woke").write_text(str(ask(os.environ["RAFT_CHANNEL_TOKEN"]))); time.sleep(60)


if __name__ == "__main__": program(sys.argv[1:])
