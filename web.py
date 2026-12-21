"""Local web page for auditor.py. Only reachable from this PC."""
import json
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer

from Auditor import BASELINE, my_network, scan

ADDRESS = "127.0.0.1:8000"

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Home Network Auditor</title>
  <style>
    :root {{
      --ink: #172033;
      --muted: #68738a;
      --line: #dde3ee;
      --panel: rgba(255, 255, 255, .94);
      --brand: #5b5bd6;
      --brand-dark: #4545b5;
      --safe: #138a72;
      --safe-bg: #e5f6f1;
      --warn: #9a6700;
      --warn-bg: #fff3d6;
      --danger: #b42318;
      --danger-bg: #fee9e7;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      min-height: 100vh;
      color: var(--ink);
      font-family: Inter, Segoe UI, system-ui, -apple-system, sans-serif;
      background:
        radial-gradient(circle at 12% 8%, rgba(91, 91, 214, .13), transparent 27rem),
        radial-gradient(circle at 92% 92%, rgba(19, 138, 114, .10), transparent 24rem),
        #f4f6fb;
    }}
    .shell {{ max-width: 1120px; margin: 0 auto; padding: 28px 20px 48px; }}
    header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      margin-bottom: 22px;
    }}
    .brand {{ display: flex; align-items: center; gap: 12px; }}
    .mark {{
      width: 44px; height: 44px; border-radius: 14px;
      display: grid; place-items: center;
      color: white;
      background: linear-gradient(135deg, #6d6de8, #4545b5);
      box-shadow: 0 10px 24px rgba(69, 69, 181, .22);
      font-size: 21px;
    }}
    h1 {{ margin: 0; font-size: clamp(20px, 3vw, 28px); letter-spacing: -.03em; }}
    .subtitle {{ margin: 4px 0 0; color: var(--muted); font-size: 13px; }}
    .local {{
      flex: none; border: 1px solid #dfe4ef; background: rgba(255,255,255,.75);
      border-radius: 999px; padding: 8px 12px; color: var(--muted); font-size: 12px;
    }}
    .local::before {{
      content: ""; display: inline-block; width: 7px; height: 7px;
      margin-right: 7px; border-radius: 50%; background: #22a47a;
      box-shadow: 0 0 0 3px #dff4ed;
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid rgba(220, 226, 238, .95);
      border-radius: 20px;
      box-shadow: 0 18px 45px rgba(35, 48, 84, .07);
      overflow: hidden;
    }}
    .toolbar {{
      display: flex; align-items: center; justify-content: space-between;
      gap: 16px; padding: 18px 20px; border-bottom: 1px solid var(--line);
    }}
    .scan-copy {{ color: var(--muted); font-size: 13px; }}
    button {{
      appearance: none; border: 0; border-radius: 11px;
      padding: 11px 16px; color: white; font: 700 14px inherit;
      background: var(--brand); cursor: pointer;
      box-shadow: 0 8px 18px rgba(91,91,214,.20);
      transition: transform .15s, background .15s, box-shadow .15s;
    }}
    button:hover {{ background: var(--brand-dark); transform: translateY(-1px); }}
    button:disabled {{ cursor: wait; opacity: .75; transform: none; }}
    .content {{ padding: 20px; }}
    .notice {{
      margin: 0 0 16px; border-radius: 12px; padding: 12px 14px;
      color: #466251; background: #edf8f3; border: 1px solid #d1eee1;
      font-size: 13px;
    }}
    .stats {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 16px; }}
    .stat {{ padding: 14px 16px; border: 1px solid var(--line); border-radius: 14px; background: white; }}
    .stat-label {{ display: block; color: var(--muted); font-size: 12px; margin-bottom: 5px; }}
    .stat-value {{ font-size: 24px; line-height: 1; font-weight: 750; }}
    .table-wrap {{ overflow-x: auto; border: 1px solid var(--line); border-radius: 14px; }}
    table {{ width: 100%; border-collapse: collapse; min-width: 760px; }}
    th {{
      text-align: left; padding: 12px 14px; color: var(--muted);
      background: #f8f9fc; font-size: 11px; text-transform: uppercase; letter-spacing: .06em;
      border-bottom: 1px solid var(--line);
    }}
    td {{ padding: 14px; border-bottom: 1px solid #edf0f5; font-size: 13px; }}
    tbody tr:last-child td {{ border-bottom: 0; }}
    tbody tr {{ transition: background .12s; }}
    tbody tr:hover {{ background: #fafaff; }}
    .ip {{ font-weight: 750; font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }}
    .mac {{ color: var(--muted); font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }}
    .ports {{ color: var(--muted); }}
    .badge {{
      display: inline-flex; align-items: center; width: fit-content;
      border-radius: 999px; padding: 6px 9px; font-size: 12px; font-weight: 700;
    }}
    .badge-safe {{ color: var(--safe); background: var(--safe-bg); }}
    .badge-warn {{ color: var(--warn); background: var(--warn-bg); }}
    .badge-danger {{ color: var(--danger); background: var(--danger-bg); }}
    .error {{ color: var(--danger); background: var(--danger-bg); border: 1px solid #facbc6; }}
    .empty {{ text-align: center; color: var(--muted); padding: 28px 16px; }}
    @media (max-width: 700px) {{
      .shell {{ padding: 18px 12px 32px; }}
      header {{ align-items: flex-start; }}
      .local {{ display: none; }}
      .toolbar {{ align-items: stretch; flex-direction: column; }}
      button {{ width: 100%; }}
      .stats {{ grid-template-columns: 1fr; }}
      .content {{ padding: 14px; }}
    }}
  </style>
</head>
<body>
  <main class="shell">
    <header>
      <div class="brand">
        <div class="mark" aria-hidden="true">&#9638;</div>
        <div>
          <h1>Home Network Auditor</h1>
          <p class="subtitle">Local device and port monitoring</p>
        </div>
      </div>
      <span class="local">Localhost only</span>
    </header>
    <section class="panel">
      <div class="toolbar">
        <span class="scan-copy">Compare discovered devices with your saved baseline</span>
        <form action="/check" method="get" onsubmit="scan.disabled=true;scan.textContent='Scanning...';">
          <button id="scan" type="submit">Run scan</button>
        </form>
      </div>
      <div class="content">{body}</div>
    </section>
  </main>
</body>
</html>"""


def check():
    current = scan(my_network())
    first = not BASELINE.exists()
    if first:
        BASELINE.write_text(json.dumps(current, indent=2))
    old = json.loads(BASELINE.read_text())

    rows = ""
    known_count = 0
    new_count = 0
    changed_count = 0

    for key, d in current.items():
        new_ports = set(d["ports"]) - set(old.get(key, {}).get("ports", []))

        if key not in old:
            status = "New device"
            badge = "badge-danger"
            new_count += 1
        elif new_ports:
            status = f"{len(new_ports)} new port{'s' if len(new_ports) != 1 else ''}"
            badge = "badge-warn"
            changed_count += 1
        else:
            status = "Known"
            badge = "badge-safe"
            known_count += 1

        ports = ", ".join(str(port) for port in d["ports"]) if d["ports"] else "None"
        cells = [d["ip"], key, d["vendor"], str(d["ports"]), status]
        rows += (
            "<tr>"
            f"<td><span class=\"ip\">{escape(str(cells[0]))}</span></td>"
            f"<td><span class=\"mac\">{escape(str(cells[1]))}</span></td>"
            f"<td>{escape(str(cells[2]))}</td>"
            f"<td><span class=\"ports\">{escape(ports)}</span></td>"
            f"<td><span class=\"badge {badge}\">{escape(status)}</span></td>"
            "</tr>"
        )

    notice = (
        "<p class=\"notice\"><strong>Baseline created.</strong> The discovered devices are now saved as a reference for future scans.</p>"
        if first else ""
    )
    empty = "<p class=\"empty\">No devices were found during this scan.</p>" if not rows else ""
    table = (
        "<div class=\"table-wrap\"><table>"
        "<thead><tr><th>IP address</th><th>MAC address</th><th>Manufacturer</th>"
        "<th>Open ports</th><th>Status</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
    ) if rows else empty

    return (
        f"{notice}"
        "<div class=\"stats\">"
        f"<div class=\"stat\"><span class=\"stat-label\">Devices found</span><span class=\"stat-value\">{len(current)}</span></div>"
        f"<div class=\"stat\"><span class=\"stat-label\">Known devices</span><span class=\"stat-value\">{known_count}</span></div>"
        f"<div class=\"stat\"><span class=\"stat-label\">Alerts</span><span class=\"stat-value\">{new_count + changed_count}</span></div>"
        "</div>"
        f"{table}"
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") != ADDRESS:
            self.send_error(403)
            return
        try:
            body = check() if self.path.startswith("/check") else (
                "<div class=\"notice\"><strong>Ready to scan.</strong> "
                "Run a network check to see devices, open ports, and baseline changes.</div>"
                "<div class=\"stats\">"
                "<div class=\"stat\"><span class=\"stat-label\">Devices</span><span class=\"stat-value\">-</span></div>"
                "<div class=\"stat\"><span class=\"stat-label\">Open ports</span><span class=\"stat-value\">-</span></div>"
                "<div class=\"stat\"><span class=\"stat-label\">Alerts</span><span class=\"stat-value\">-</span></div>"
                "</div>"
            )
        except Exception as error:
            body = (
                "<p class=\"notice error\"><strong>Scan could not start.</strong> "
                f"{escape(str(error))}</p>"
            )
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE.format(body=body).encode())


print(f"Open http://{ADDRESS} in your browser. Press Ctrl+C to stop.")
HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()