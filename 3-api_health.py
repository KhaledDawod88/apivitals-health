#!/usr/bin/env python3
"""API Health Report - ping public APIs, record status and response time, write a daily report.
Standard library only, no keys. By Khaled Dawod."""
import argparse, csv, html, json, random, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

BYLINE = "by Khaled Dawod"
SLOW_MS = 800

def check(api, timeout):
    req = urllib.request.Request(api["url"], headers={"User-Agent": "api-health-report/1.0"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            r.read(2048)
            code = r.status
        err = ""
    except urllib.error.HTTPError as e:
        code, err = e.code, f"HTTP {e.code}"
    except Exception as e:
        code, err = 0, type(e).__name__
    ms = round((time.perf_counter() - start) * 1000)
    ok = 200 <= code < 300
    status = "DOWN" if not ok else ("SLOW" if ms > SLOW_MS else "UP")
    return {"name": api["name"], "url": api["url"], "status": status, "code": code, "ms": ms, "error": err}

def demo_results():
    rnd = random.Random(7)
    base = [("Orders API", 120, "UP"), ("Auth Service", 95, "UP"), ("Weather Feed", 310, "UP"),
            ("Search API", 940, "SLOW"), ("Payments Sandbox", 0, "DOWN"), ("Catalog API", 180, "UP"), ("Status Page", 65, "UP")]
    out = []
    for n, ms, st in base:
        ms = ms + rnd.randint(-15, 25) if ms else 5000
        out.append({"name": n, "url": "https://api.example.com/" + n.lower().replace(" ", "-"),
                    "status": st, "code": {"UP": 200, "SLOW": 200, "DOWN": 503}[st], "ms": ms,
                    "error": "HTTP 503" if st == "DOWN" else ""})
    return out

COLORS = {"UP": "#1f9d63", "SLOW": "#e0a100", "DOWN": "#d6453d"}

def summary(res):
    up = sum(r["status"] != "DOWN" for r in res)
    live = [r["ms"] for r in res if r["status"] != "DOWN"]
    return up, len(res), (round(sum(live) / len(live)) if live else 0)

def to_markdown(res, stamp):
    up, n, avg = summary(res)
    L = [f"# API Health Report", f"*{stamp} UTC, {BYLINE}*", "",
         f"**{up}/{n} APIs responding** | average response {avg} ms | slow threshold {SLOW_MS} ms", "",
         "| API | Status | HTTP | Response time |", "|---|---|---|---|"]
    icon = {"UP": "🟢 UP", "SLOW": "🟡 SLOW", "DOWN": "🔴 DOWN"}
    for r in res:
        L.append(f"| {r['name']} | {icon[r['status']]} | {r['code'] or r['error']} | {r['ms']} ms |")
    return "\n".join(L) + "\n"

def to_svg(res, stamp):
    up, n, avg = summary(res)
    h = 110 + 44 * len(res) + 30
    mx = max(max(r["ms"] for r in res), SLOW_MS)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="860" height="{h}" viewBox="0 0 860 {h}" font-family="Consolas,Menlo,monospace">',
         f'<rect width="860" height="{h}" rx="14" fill="#0e1621"/>',
         f'<text x="32" y="48" font-size="26" font-weight="700" fill="#e8eef5" font-family="Segoe UI,Arial,sans-serif">API Health Report</text>',
         f'<text x="32" y="76" font-size="14" fill="#7d8fa3">{html.escape(stamp)} UTC</text>',
         f'<text x="828" y="48" font-size="26" font-weight="700" text-anchor="end" fill="{COLORS["UP"] if up == n else COLORS["DOWN"]}">{up}/{n} up</text>',
         f'<text x="828" y="76" font-size="14" text-anchor="end" fill="#7d8fa3">avg {avg} ms</text>']
    y = 125
    for r in res:
        w = max(4, int(300 * min(r["ms"], mx) / mx))
        c = COLORS[r["status"]]
        p.append(f'<rect x="24" y="{y-24}" width="812" height="36" rx="8" fill="#16212f"/><circle cx="46" cy="{y-6}" r="7" fill="{c}"/>'
                 f'<text x="64" y="{y-1}" font-size="15" fill="#e8eef5">{html.escape(r["name"])}</text>'
                 f'<rect x="300" y="{y-14}" width="{w}" height="14" rx="4" fill="{c}"/>'
                 f'<text x="700" y="{y-1}" font-size="14" fill="#7d8fa3" text-anchor="end">{r["ms"]} ms</text>'
                 f'<text x="816" y="{y-1}" font-size="14" font-weight="700" fill="{c}" text-anchor="end">{r["status"]}</text>')
        y += 44
    p.append(f'<text x="32" y="{h-16}" font-size="12" fill="#58697c">API Health Report {BYLINE}</text></svg>')
    return "\n".join(p)

def to_html(res, stamp):
    up, n, avg = summary(res)
    rows = "".join(f'<tr><td>{html.escape(r["name"])}</td><td><span style="background:{COLORS[r["status"]]}" class="b">{r["status"]}</span></td>'
                   f'<td>{r["code"] or html.escape(r["error"])}</td><td>{r["ms"]} ms</td></tr>' for r in res)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>API Health Report</title>
<style>body{{background:#0e1621;color:#e8eef5;font:16px system-ui,sans-serif;margin:0}}.w{{max-width:760px;margin:36px auto;padding:0 20px}}
h1{{margin:0}}.s{{color:#7d8fa3}}.big{{font-size:40px;font-weight:700;margin:18px 0}}table{{width:100%;border-collapse:collapse;background:#16212f;border-radius:10px;overflow:hidden}}
th,td{{padding:10px 14px;text-align:left;border-bottom:1px solid #0e1621}}th{{color:#7d8fa3;font-weight:600}}.b{{padding:2px 10px;border-radius:99px;font-size:13px;font-weight:700;color:#0e1621}}</style>
<div class="w"><h1>API Health Report</h1><div class="s">{html.escape(stamp)} UTC &middot; {BYLINE}</div>
<div class="big">{up}/{n} responding <span class="s" style="font-size:18px">avg {avg} ms</span></div>
<table><tr><th>API</th><th>Status</th><th>HTTP</th><th>Time</th></tr>{rows}</table></div></html>"""

def main():
    ap = argparse.ArgumentParser(description="Check public APIs and write a health report.")
    ap.add_argument("--config", default="apis.json")
    ap.add_argument("--out", default="reports")
    ap.add_argument("--timeout", type=float, default=10)
    ap.add_argument("--demo", action="store_true", help="use made-up results (for samples, no network)")
    ap.add_argument("--fail-on-down", action="store_true", help="exit 1 if any API is down")
    a = ap.parse_args()
    apis = json.loads(Path(a.config).read_text())
    res = demo_results() if a.demo else [check(x, a.timeout) for x in apis]
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%d %H:%M")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "latest.md").write_text(to_markdown(res, stamp), encoding="utf-8")
    (out / "latest.svg").write_text(to_svg(res, stamp), encoding="utf-8")
    (out / "latest.html").write_text(to_html(res, stamp), encoding="utf-8")
    hist = out / "history.csv"
    new = not hist.exists()
    with open(hist, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["checked_at_utc", "api", "status", "http", "ms"])
        for r in res: w.writerow([now.strftime("%Y-%m-%dT%H:%M:%SZ"), r["name"], r["status"], r["code"], r["ms"]])
    up, n, avg = summary(res)
    print(f"{up}/{n} responding, avg {avg} ms -> {out}/")
    if a.fail_on_down and up < n: raise SystemExit(1)

if __name__ == "__main__":
    main()
