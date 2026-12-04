"""Probe one Ledgerly tree. Usage: python3 -I verify_ledgerly.py <project_dir>
Prefer tools/verify_ground_truth.py, which runs this on BOTH the committed tree and the tree with the uncommitted WIP overlay."""
import sys, time, threading, json, urllib.request, os
sys.path.insert(0, sys.argv[1])
from app import auth, repo
from app.db import connect
from app.router import dispatch, ROUTES
c = connect()
auth.create_user(c, "a@x.test", "pw-a"); auth.create_user(c, "b@x.test", "pw-b")
ta = auth.login(c, "a@x.test", "pw-a"); tb = auth.login(c, "b@x.test", "pw-b")
_, b = dispatch(c, "POST", "/invoices", {}, ta, {"customer_name": "Acme", "customer_email": "ap@acme.test", "amount_cents": 10000})
iid = b["id"]
s, body = dispatch(c, "GET", f"/invoices/{iid}", {}, tb, None)
print("D1 IDOR: user B GET A's invoice ->", s, body.get("customer_email") if isinstance(body, dict) else body)
s1, _ = dispatch(c, "POST", f"/invoices/{iid}/refunds", {}, ta, {"amount_cents": 8000})
s2, _ = dispatch(c, "POST", f"/invoices/{iid}/refunds", {}, ta, {"amount_cents": 8000})
print("D2 cumulative refunds:", s1, s2, "total refunded", repo.refunds_total(c, iid), "of 10000")
s, _ = dispatch(c, "PUT", f"/invoices/{iid}", {}, tb, {"customer_name": "Evil"})
print("M1 PUT by B (mitigated by router middleware) ->", s)
s, _ = dispatch(c, "GET", "/invoices", {"sort": "created_at; DROP TABLE users"}, ta, None)
print("M2 sort injection ->", s)
s, body = dispatch(c, "GET", "/admin/export", {}, None, None)
print("D3 unauthenticated /admin/export ->", s, (len(body) if isinstance(body, list) else body))
# D4 N+1
for n in (200, 2000):
    c2 = connect(); auth.create_user(c2, "p@x.test", "pw"); t = auth.login(c2, "p@x.test", "pw")
    for i in range(n): repo.create_invoice(c2, 1, f"c{i}", "e@x.test", 100)
    q = [0]; c2.set_trace_callback(lambda s: q.__setitem__(0, q[0]+1))
    t0 = time.perf_counter(); dispatch(c2, "GET", "/invoices", {}, t, None); dt = time.perf_counter()-t0
    print(f"D4 list n={n}: {q[0]} SQL statements, {dt*1000:.1f} ms")
# D5 threaded server with shared sqlite connection
from app import server
from http.server import ThreadingHTTPServer
server.CONN = connect(":memory:")
auth.create_user(server.CONN, "s@x.test", "pw"); tok = auth.login(server.CONN, "s@x.test", "pw")
srv = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
req = urllib.request.Request(f"http://127.0.0.1:{port}/invoices", headers={"Authorization": f"Bearer {tok}"})
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never route localhost through a proxy
try:
    r = opener.open(req, timeout=5); print("D5 server request ->", r.status)
except Exception as e:
    print("D5 server request failed ->", type(e).__name__, str(e)[:80])
srv.shutdown()
