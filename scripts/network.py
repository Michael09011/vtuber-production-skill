"""Observe a trusted loopback app. Chromium auto-grants synthetic media; not network isolation."""
import argparse
import json
from collections import Counter
from urllib.parse import urlsplit


def allowed(url, port):
    p = urlsplit(url)
    return p.scheme in ("ws", "http") and p.netloc == f"127.0.0.1:{port}"


def run(port, browser_path, seconds, clicks):
    from playwright.sync_api import sync_playwright
    stats = Counter()

    def route(r):
        if allowed(r.request.url, port):
            return r.continue_()
        stats["http_guard"] += 1
        r.abort()

    def socket(ws):
        if allowed(ws.url, port):
            return ws.connect_to_server()
        stats["ws_guard"] += 1
        ws.close()

    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=browser_path, args=[
            "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"])
        c = b.new_context(service_workers="block")
        c.route("**/*", route)
        c.route_web_socket("**/*", socket)
        page = c.new_page()
        page.add_init_script("""window.__blockedConnections=0;
          addEventListener('securitypolicyviolation', e=>{
            if(e.effectiveDirective==='connect-src' && e.disposition==='enforce')
              window.__blockedConnections++
          })""")
        res = page.goto(f"http://127.0.0.1:{port}/")
        if not res or not res.ok:
            raise ValueError("local page unavailable")
        for selector in clicks:
            page.locator(selector).click(timeout=8000)
        page.wait_for_timeout(1000*seconds)
        stats["csp_blocks"] = page.evaluate("window.__blockedConnections")
        page.evaluate("fetch('https://example.invalid/probe').catch(()=>null)")
        page.wait_for_timeout(400)
        stats["control_blocked_by_csp"] = page.evaluate(
            "window.__blockedConnections") > stats["csp_blocks"]
        b.close()
    return dict(stats)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("port", type=int)
    p.add_argument("--chromium")
    p.add_argument("--seconds", type=int, default=65)
    p.add_argument("--click", action="append", default=[])
    a = p.parse_args()
    stats = run(a.port, a.chromium, a.seconds, a.click)
    print(json.dumps(stats))
    raise SystemExit(int(not stats["control_blocked_by_csp"] or
                         bool(stats.get("ws_guard") or stats.get("http_guard"))))
