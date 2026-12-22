"""Run: python3 test_server.py. No model calls, ask_model is faked."""
import json, shutil, tempfile, threading, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from pathlib import Path
import server

d = Path(tempfile.mkdtemp())
shutil.copy(Path(server.__file__).parent.parent / "assets" / "content.example.json", d / "content.json")
c = server.Course(d)
q1, q2 = list(c.basics)
app = c.c["application"][0]

c.ask_model = lambda p: {"points": [1, 0.5, 0], "wrong": []}
assert c.grade(q1, "a")["percent"] == 50
c.ask_model = lambda p: {"points": [0, 0, 0], "wrong": ["x"]}
assert c.grade(q2, "b")["percent"] == 0
assert c.next() == q2, "unpassed topic comes before application"
c.ask_model = lambda p: {"points": [1, 1, 1], "wrong": []}
c.grade(q2, "c")
assert c.next(q2) in (app, q1), "application only after all topics passed"
c.ask_model = lambda p: {"points": [1]}
try:
    c.grade(q1, "d"); raise SystemExit("short rubric accepted")
except RuntimeError:
    pass

srv = ThreadingHTTPServer(("127.0.0.1", 0), server.handler(c, 0))
port = srv.server_address[1]
srv.RequestHandlerClass = server.handler(c, port)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{port}"
def status(path, data=None, origin=None):
    req = urllib.request.Request(base + path, data=data, headers={"Origin": origin} if origin else {})
    try:
        return urllib.request.urlopen(req).status
    except urllib.error.HTTPError as e:
        return e.code
assert status("/") == 200 and status("/api/state") == 200
assert status("/api/answer", b"{}", "http://evil.example") == 403
assert status("/api/answer", b"{}") == 403
assert status("/images/..%2fcontent.json") == 404 and status("/content.json") == 404
srv.shutdown(); shutil.rmtree(d)
print("OK")
