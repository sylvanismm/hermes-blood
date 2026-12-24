"""Fake OpenAI-compatible streaming server for end-to-end checks. Usage: fake_model.py PORT LOGFILE

Replies are chosen by the last user message:
  "slow"           ten words, 0.3 s apart
  "tool NAME JSON" one call to that tool, then a closing line once its result comes back
  "fail"           HTTP 500        "cut"  stream ends without a finish
  "bad"            HTTP 400        "later"  HTTP 429 asking to wait an hour
  "flaky KIND"     fails once, then answers. KIND: 429 (Retry-After 2), empty, stream (error in the stream), drop
  anything else    "You said: ..."
Every request body is appended to LOGFILE as one JSON line (the key only as "auth": true/false).
  "quirk KIND"     reads a.txt and b.txt the way odd servers do. KIND: index0 (both calls under index 0), reason (HTTP 400
                   unless reasoning comes back), noreason (HTTP 400 if it does), badargs (broken arguments), null ("error": null)
  "overflow"       HTTP 400 about the context length until the chat is under 1200 characters
A model name that starts with "NNN-" always gets that HTTP status. A picture gets "I see TYPE of N bytes".
/anthropic/v1/messages speaks Anthropic's API, as strict as the real one. It signs its thinking and refuses a block whose
signature doesn't fit what now comes before it. Messages there: "tool NAME JSON", "both" (reads a.txt and b.txt, with thinking
in between), "busy" (overloaded inside the stream, once), "refuse" (the model declines), "stale" (refuses all thinking), anything else.
"""
import base64, hashlib, json, re, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, LOG = int(sys.argv[1]), sys.argv[2]

seen = set()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def note(self, body):
        key = self.headers.get("x-api-key") or (self.headers.get("Authorization") or "").removeprefix("Bearer ")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"path": self.path, "host": self.headers["Host"], "key": key, "auth": self.headers.get("Authorization") == "Bearer test-key", "body": body}) + "\n")

    def do_GET(self):
        self.note({"model": "(list)"})
        models = [{"id": "sized", "max_input_tokens": 222000, "max_tokens": 64000} if "anthropic" in self.path else {"id": "sized", "context_length": 65536}, {"id": "unsized"}]
        out = json.dumps({"data": models}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.note(body)
        if re.match(r"\d{3}-", body["model"]): return self.refuse(int(body["model"][:3]))
        if self.path == "/anthropic/v1/messages": return self.claude(body)
        msgs = body["messages"]
        if isinstance(msgs[-1]["content"], list):
            text, image = msgs[-1]["content"]
            kind, data = image["image_url"]["url"].removeprefix("data:").split(";base64,")
            self.send_response(200); self.end_headers()
            self.text([f"I see {kind} of {len(base64.b64decode(data, validate=True))} bytes"]); return self.end("stop")
        extra = {k for m in msgs for k in m} - {"role", "content", "tool_calls", "tool_call_id", "reasoning_content", "reasoning_details"}
        if extra: return self.refuse(400, why=f"unknown fields {extra}")
        last = msgs[-1]
        user = next((m["content"] for m in reversed(msgs) if m["role"] == "user"), "")
        if user == "fail": return self.refuse(500)
        if user == "bad": return self.refuse(400)
        if user == "later": return self.refuse(429, 3600)
        if any("Summarize this conversation" in str(m["content"]) for m in msgs): user = "summary"
        if "overflow" in user and sum(len(m["content"]) for m in msgs[1:]) > 1200: return self.refuse(400, why="maximum context length is 300 tokens")
        quirk = user[6:] if user.startswith("quirk ") else ""
        echoed = any(m.get("reasoning_content") or m.get("reasoning_details") for m in msgs)
        if last["role"] == "tool" and quirk == "reason" and not echoed: return self.refuse(400, why="reasoning_content must be passed back")
        if last["role"] == "tool" and quirk == "noreason" and echoed: return self.refuse(400, why="unknown field reasoning_content")
        for m in msgs:
            for c in m.get("tool_calls", []):
                try: json.loads(c["function"]["arguments"])
                except ValueError: return self.refuse(400, why="arguments are not JSON")
        flaky = user[6:] if user.startswith("flaky ") and (body["model"], user) not in seen else ""
        seen.add((body["model"], user))
        if flaky == "429": return self.refuse(429, 2)
        if flaky == "drop": return self.connection.shutdown(2)
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
        if flaky == "empty": return
        if flaky == "stream":
            self.wfile.write(b'data: {"error":{"code":502,"message":"upstream is down"}}\n\n')
            return
        if last["role"] == "tool":
            self.text(["Tool said: "] + [m["content"][:400] + "\n" for m in msgs[max(i for i, m in enumerate(msgs) if m["role"] == "user"):] if m["role"] == "tool"])
        elif quirk == "null":
            self.wfile.write(b'data: {"error":null,"choices":[{"delta":{"content":"null is fine"}}]}\n\n')
        elif quirk:
            self.ev({"reasoning_content": "hmm", "reasoning_details": [{"type": "reasoning.text", "text": "hmm"}]})
            for i, n in enumerate("ab"):
                self.ev({"tool_calls": [{"index": 0 if quirk == "index0" else i, "id": f"call_{n}", "function": {"name": "read_file", "arguments": json.dumps({"path": f"{n}.txt", "offset": None})[: 9 if quirk == "badargs" else None]}}]})
            self.end("tool_calls")
            return
        elif user.startswith("tool "):
            _, name, args = user.split(" ", 2)
            half = len(args) // 2
            self.ev({"tool_calls": [{"index": 0, "id": "call_1", "type": "function", "function": {"name": name, "arguments": ""}}]})
            self.ev({"tool_calls": [{"index": 0, "function": {"arguments": args[:half]}}]})
            self.ev({"tool_calls": [{"index": 0, "function": {"arguments": args[half:]}}]})
            self.end("tool_calls")
            return
        elif user == "slow":
            self.text([f"word{i} " for i in range(10)], 0.3)
        elif user == "cut":
            self.ev({"content": "partial"})
            return
        else:
            self.text(["You said: ", user[:200], " \u276f caf\u00e9 \u4f60\u597d"])
        self.end("stop")

    def claude(self, body):
        def bad(why): return self.refuse(400, why=why)
        if self.headers.get("anthropic-version") != "2026-10-21": return bad("wrong anthropic-version")
        if self.headers.get("Authorization"): return bad("two kinds of key")
        extra = set(body) - {"model", "max_tokens", "stream", "system", "tools", "messages"}
        if extra or not 0 < body.get("max_tokens", 0) <= 64000: return bad(f"bad fields {extra}")
        def plain(x):  # cache marks aren't content
            if isinstance(x, list): return [plain(i) for i in x]
            return {k: plain(v) for k, v in x.items() if k != "cache_control"} if isinstance(x, dict) else x
        def sign(before): return hashlib.sha256(json.dumps([body["model"], plain(body.get("system")), plain(body.get("tools")), before], sort_keys=True).encode()).hexdigest() + "+/="
        if json.dumps(body).count('"cache_control"') > 4: return bad("too many cache marks")
        for t in body.get("tools", []):
            if set(t) != {"name", "description", "input_schema"}: return bad(f"bad tool {t}")
        msgs, open_calls, before = body["messages"], set(), []
        for i, m in enumerate(msgs):
            if set(m) != {"role", "content"} or m["role"] != ("assistant" if i % 2 else "user") or not m["content"]: return bad(f"messages.{i}: bad message")
            results = {b["tool_use_id"] for b in m["content"] if b["type"] == "tool_result"}
            if m["role"] == "user" and results != open_calls: return bad(f"messages.{i}: calls {open_calls} got results for {results}")
            open_calls, now = set(), []
            for n, b in enumerate(m["content"]):
                if b["type"] == "text" and not b["text"].strip(): return bad("text content blocks must contain non-whitespace text")
                if b["type"] == "tool_use":
                    if not re.fullmatch(r"[a-zA-Z0-9_-]+", b["id"]) or not isinstance(b["input"], dict): return bad(f"bad call {b}")
                    open_calls.add(b["id"])
                if b["type"] == "thinking" and b["signature"] != sign(before + [["assistant", now]]):
                    return bad(f"messages.{i}.content.{n}: Invalid `signature` in `thinking` block. The block is bound to a different conversation.")
                now.append(plain(b))
            before.append([m["role"], now])
        if len(msgs) % 2 == 0 or open_calls: return bad("the last message must be the user's")

        last = msgs[-1]["content"]
        user = next((b["text"] for m in reversed(msgs) for b in reversed(m["content"]) if m["role"] == "user" and b["type"] == "text"), "")
        if user == "stale" and '"thinking"' in json.dumps(msgs): return bad("messages.1.content.0: Invalid `signature` in `thinking` block. The block is bound to a different conversation.")
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()
        def ev(kind, **data): self.wfile.write(f"event: {kind}\ndata: {json.dumps({'type': kind, **data})}\n\n".encode()); self.wfile.flush()
        if user == "busy" and (body["model"], user) not in seen:
            seen.add((body["model"], user))
            return ev("error", error={"type": "overloaded_error", "message": "Overloaded"})
        ev("message_start", message={"id": "msg_1", "role": "assistant", "content": [], "usage": {"input_tokens": 20, "cache_read_input_tokens": 100, "cache_creation_input_tokens": 0, "output_tokens": 1}})
        ev("ping")
        sent = []
        def block(start, *deltas):
            n = len(sent)
            ev("content_block_start", index=n, content_block=start)
            for d in deltas: ev("content_block_delta", index=n, delta=d)
            ev("content_block_stop", index=n)
        def think():
            s = sign(before + [["assistant", list(sent)]])
            block({"type": "thinking", "thinking": "", "signature": ""}, {"type": "thinking_delta", "thinking": ""}, {"type": "signature_delta", "signature": s})
            sent.append({"type": "thinking", "thinking": "", "signature": s})
        def say(t):
            block({"type": "text", "text": ""}, {"type": "text_delta", "text": t[:3]}, {"type": "text_delta", "text": t[3:]})
            sent.append({"type": "text", "text": t})
        def call(id, name, args):
            j = json.dumps(args)
            block({"type": "tool_use", "id": id, "name": name, "input": {}}, *({"type": "input_json_delta", "partial_json": p} for p in ("", j[:5], j[5:])))
            sent.append({"type": "tool_use", "id": id, "name": name, "input": args})
        def end(why):
            ev("message_delta", delta={"stop_reason": why, "stop_sequence": None}, usage={"output_tokens": 8}); ev("message_stop")
        image = next((b for b in last if b["type"] == "image"), None)
        if user == "refuse": return end("refusal")
        if image and user == "slow": time.sleep(6)
        if image: say(f"I see {image['source']['media_type']} of {len(base64.b64decode(image['source']['data'], validate=True))} bytes")
        elif "Summarize this conversation" in user: say("a summary")
        elif last[-1]["type"] == "tool_result":
            think(); say("Tool said: " + "\n".join(b["content"][:400] for b in last if b["type"] == "tool_result"))
        elif user == "both":
            think(); say("I'll read both."); call("toolu_a", "read_file", {"path": "a.txt"}); think(); call("toolu_b", "read_file", {"path": "b.txt"})
            return end("tool_use")
        elif user.startswith("tool "):
            _, name, args = user.split(" ", 2)
            think(); call("toolu_1", name, json.loads(args))
            return end("tool_use")
        else:
            think(); say("You said: " + user[:200])
        end("end_turn")

    def refuse(self, status, wait=None, why="the fake server was told to fail"):
        out = json.dumps({"error": {"message": why}}).encode()
        self.send_response(status); self.send_header("Content-Length", str(len(out)))
        if wait: self.send_header("Retry-After", str(wait))
        self.end_headers(); self.wfile.write(out)

    def ev(self, delta, finish=None, usage=None):
        d = {"choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
        if usage: d["usage"] = usage
        self.wfile.write(f"data: {json.dumps(d)}\n\n".encode()); self.wfile.flush()

    def text(self, parts, gap=0.0):
        for p in parts:
            self.ev({"content": p}); time.sleep(gap)

    def end(self, why):
        self.ev({}, why, {"prompt_tokens": 120, "completion_tokens": 8, "total_tokens": 128})
        self.wfile.write(b"data: [DONE]\n\n")


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
