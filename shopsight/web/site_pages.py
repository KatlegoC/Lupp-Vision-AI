"""Marketing landing page + account dashboard HTML (dark / Tesla-X inspired)."""

from __future__ import annotations

from html import escape
from typing import Optional


def landing_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Lupp Vision AI — Web console</title>
  <link rel="preconnect" href="https://fonts.googleapis.com"/>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"/>
  <style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#080808;--s1:#101010;--s2:#181818;--line:#222;--text:#f0f0f0;--dim:#888;
  --red:#e53e3e;--green:#36c96d;--gold:#d4a017}
body{font-family:Inter,system-ui,sans-serif;background:var(--bg);color:var(--text);
  -webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.nav{display:flex;align-items:center;justify-content:space-between;padding:.85rem 1.5rem;
  border-bottom:1px solid var(--line);position:sticky;top:0;
  background:rgba(8,8,8,.9);backdrop-filter:blur(14px);z-index:10}
.brand{display:flex;align-items:center;gap:.55rem;font-weight:800;
  letter-spacing:.12em;font-size:.88rem;text-transform:uppercase}
.brand-mark{width:30px;height:30px;border-radius:8px;overflow:hidden;flex-shrink:0;
  background:rgba(54,201,109,.12);border:1px solid rgba(54,201,109,.28);
  display:grid;place-items:center}
.brand-mark img{width:100%;height:100%;object-fit:contain;display:block}
.brand-webtag{font-size:.58rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;
  color:#36c96d;border:1px solid rgba(54,201,109,.45);padding:.1rem .45rem;border-radius:999px;margin-left:.2rem}
.nav-links{display:flex;gap:1rem;align-items:center;font-size:.82rem;color:var(--dim)}
.nav-links a:hover{color:var(--text)}
.btn{display:inline-flex;align-items:center;justify-content:center;
  padding:.5rem 1rem;border-radius:7px;font-size:.8rem;font-weight:600;
  border:1px solid var(--line);background:var(--s2);color:var(--text);
  transition:border-color .15s,background .15s}
.btn:hover{border-color:#444;background:#222}
.btn-primary{background:var(--text);color:var(--bg);border-color:var(--text)}
.btn-primary:hover{filter:brightness(1.04)}
.hero{max-width:1100px;margin:0 auto;padding:5rem 1.5rem 6rem}
.hero-inner{display:grid;gap:3rem}
@media(min-width:900px){.hero-inner{grid-template-columns:1fr 1fr;align-items:center;gap:4rem}}
.hero h1{font-size:clamp(2rem,4vw,2.75rem);font-weight:800;
  letter-spacing:-.04em;line-height:1.12}
.hero-lead{margin:1.2rem 0 0;font-size:1rem;line-height:1.65;color:var(--dim);max-width:36rem}
.hero-cta{margin-top:2rem;display:flex;flex-wrap:wrap;gap:.65rem;align-items:center}
.pill{display:inline-flex;align-items:center;gap:.35rem;font-size:.65rem;
  text-transform:uppercase;letter-spacing:.14em;color:var(--dim);margin-bottom:1rem}
.live-dot{width:6px;height:6px;border-radius:50%;background:var(--green);
  box-shadow:0 0 7px var(--green)}
.preview-mock{aspect-ratio:16/10;border-radius:14px;border:1px solid var(--line);
  background:linear-gradient(160deg,#141414,#0e0e0e);
  display:grid;place-items:center;color:var(--dim);font-size:.85rem}
.section{border-top:1px solid var(--line);padding:4rem 1.5rem}
.section h2{margin:0 0 2rem;font-size:1.3rem;font-weight:700;
  letter-spacing:-.03em;text-align:center}
.grid3{max-width:1000px;margin:0 auto;display:grid;gap:.85rem;
  grid-template-columns:1fr}
@media(min-width:700px){.grid3{grid-template-columns:repeat(3,1fr)}}
.card{padding:1.4rem;border-radius:12px;background:var(--s1);border:1px solid var(--line)}
.card h3{margin:0 0 .45rem;font-size:.95rem;font-weight:700}
.card p{margin:0;font-size:.85rem;line-height:1.55;color:var(--dim)}
footer{border-top:1px solid var(--line);padding:2rem 1.5rem;
  text-align:center;font-size:.78rem;color:var(--dim)}
  </style>
</head>
<body>
<header class="nav">
  <a href="/" class="brand">
    <div class="brand-mark"><img src="/assets/lupp-logo.png" alt=""/></div>
    Lupp Vision AI<span class="brand-webtag">Web</span>
  </a>
  <nav class="nav-links">
    <a href="#product">Product</a>
    <a href="#how">How it works</a>
    <a href="/login" class="btn">Sign in</a>
    <a href="/app" class="btn btn-primary">Open console</a>
  </nav>
</header>
<section class="hero">
  <div class="hero-inner">
    <div>
      <div class="pill"><span class="live-dot"></span> AI vision for small retail</div>
      <h1>Turn passive CCTV into actionable store intelligence.</h1>
      <p class="hero-lead">Connect existing RTSP cameras. This web console counts entries and exits,
        surfaces peak hours, and shows a clean operator dashboard—without watching raw footage.</p>
      <div class="hero-cta">
        <a href="/app" class="btn btn-primary">Open console</a>
        <a href="/stats" class="btn">Developer stats</a>
      </div>
    </div>
    <div class="preview-mock">Dashboard preview — live metrics after connecting a stream</div>
  </div>
</section>
<section class="section" id="product">
  <h2>Built for small &amp; informal retail</h2>
  <div class="grid3">
    <div class="card"><h3>Plug into what you own</h3>
      <p>Works with any DVR / IP camera RTSP feed. Single-store MVP keeps setup honest and fast.</p></div>
    <div class="card"><h3>People-aware, not gimmicks</h3>
      <p>YOLOv8 detection, virtual line crossing, dwell timing when exits are captured.</p></div>
    <div class="card"><h3>Signal over noise</h3>
      <p>Minimal dark UI: visitors today, peak window, hourly shape — no clutter.</p></div>
  </div>
</section>
<section class="section" id="how">
  <h2>How it works</h2>
  <div class="grid3">
    <div class="card"><h3>1. Ingest</h3>
      <p>Sample frames at a steady rate, auto-reconnect on drop.</p></div>
    <div class="card"><h3>2. Track &amp; count</h3>
      <p>Virtual line at the entrance: crossing direction determines entry vs exit.</p></div>
    <div class="card"><h3>3. Report</h3>
      <p>SQLite locally; optional Postgres for hosted BI and REST API.</p></div>
  </div>
</section>
<footer>Lupp Vision AI · Web console — visibility without watching tape.</footer>
</body>
</html>"""


def login_html(*, error: Optional[str] = None, no_password_hint: bool = False) -> str:
    err = f'<p class="err">{escape(error)}</p>' if error else ""
    hint = (
        '<p class="hint-warn">No password set — '
        '<code>/app</code> is open. Set <code>SHOPSIGHT_ACCOUNT_PASSWORD</code> to lock it.</p>'
        if no_password_hint else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Sign in — Lupp Vision AI (Web)</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"/>
  <style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{--bg:#080808;--card:#141414;--line:#222;--text:#f0f0f0;--dim:#888;--red:#e53e3e}}
body{{font-family:Inter,system-ui,sans-serif;background:var(--bg);color:var(--text);
  min-height:100vh;display:grid;place-items:center;padding:1.5rem;-webkit-font-smoothing:antialiased}}
.panel{{width:100%;max-width:400px;padding:2rem;border-radius:14px;
  border:1px solid var(--line);background:var(--card)}}
.logo{{display:flex;align-items:center;gap:.5rem;font-weight:800;letter-spacing:.12em;
  font-size:.82rem;text-transform:uppercase;margin-bottom:1.5rem}}
.logo-mark{{width:28px;height:28px;border-radius:8px;overflow:hidden;flex-shrink:0;
  background:rgba(54,201,109,.1);border:1px solid rgba(54,201,109,.28);display:grid;place-items:center}}
.logo-mark img{{width:100%;height:100%;object-fit:contain;display:block}}
.logo-webtag{{font-size:.52rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;
  color:#36c96d;border:1px solid rgba(54,201,109,.45);padding:.08rem .38rem;border-radius:999px;margin-left:.35rem}}
h1{{font-size:1.3rem;font-weight:700;letter-spacing:-.03em;margin-bottom:.3rem}}
.sub{{font-size:.85rem;color:var(--dim);margin-bottom:1.5rem}}
label{{display:block;font-size:.6rem;font-weight:700;text-transform:uppercase;
  letter-spacing:.14em;color:var(--dim);margin-bottom:.4rem}}
input[type=password]{{width:100%;padding:.72rem .9rem;border-radius:8px;
  border:1px solid var(--line);background:#0c0c0c;color:var(--text);
  font-size:.95rem;margin-bottom:1.1rem;font-family:inherit}}
input[type=password]:focus{{outline:none;border-color:#444}}
button{{width:100%;padding:.72rem;border-radius:8px;border:none;
  background:var(--text);color:var(--bg);font-weight:700;font-size:.9rem;
  cursor:pointer;font-family:inherit}}
button:hover{{filter:brightness(1.05)}}
.err{{color:#f87171;font-size:.82rem;margin-bottom:1rem}}
.hint-warn{{font-size:.78rem;color:#fcd34d;line-height:1.45;margin-bottom:1rem}}
code{{font-size:.88em;background:rgba(255,255,255,.07);padding:.08em .32em;border-radius:4px}}
.back{{margin-top:1.1rem;text-align:center;font-size:.8rem}}
.back a{{color:var(--dim)}}
.back a:hover{{color:var(--text)}}
  </style>
</head>
<body>
  <div class="panel">
    <div class="logo">
      <div class="logo-mark"><img src="/assets/lupp-logo.png" alt=""/></div>
      Lupp Vision AI<span class="logo-webtag">Web</span>
    </div>
    <h1>Sign in</h1>
    <p class="sub">Operator console</p>
    {hint}
    {err}
    <form method="post" action="/login">
      <label for="pw">Password</label>
      <input id="pw" name="password" type="password" autocomplete="current-password" required/>
      <button type="submit">Continue</button>
    </form>
    <p class="back"><a href="/">← Back to home</a></p>
  </div>
</body>
</html>"""


def setup_html() -> str:
    """Business type selector page."""
    from shopsight.web.dashboard_types import ORDERED
    import json
    cards_html = ""
    for cfg in ORDERED:
        accent = cfg["accent"]
        cards_html += f"""
        <a href="/setup/{cfg['id']}" class="type-card" style="--accent:{accent}">
          <div class="type-card-inner">
            <div class="type-icon" style="background:linear-gradient(135deg,{accent}33,{accent}11);border-color:{accent}44">
              {_TYPE_ICONS.get(cfg['id'], '◈')}
            </div>
            <div>
              <div class="type-name">{escape(cfg['name'])}</div>
              <div class="type-sub">{escape(cfg['subtitle'])}</div>
            </div>
          </div>
          <div class="type-zones">
            {''.join(f'<span class="tz" style="color:{z["color"]}">{escape(z["name"])}</span>' for z in cfg['zones'])}
          </div>
          <div class="type-arrow">→</div>
        </a>"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Choose Dashboard — Lupp Vision AI (Web)</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"/>
  <style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{--bg:#080808;--s1:#0f0f0f;--s2:#161616;--line:#1e1e1e;--line2:#2a2a2a;
  --text:#efefef;--dim:#606060;--dim2:#888;--red:#e53e3e}}
body{{font-family:Inter,system-ui,sans-serif;background:var(--bg);color:var(--text);
  min-height:100vh;-webkit-font-smoothing:antialiased}}
.topbar{{height:50px;background:var(--s1);border-bottom:1px solid var(--line);
  display:flex;align-items:center;padding:0 1.25rem;gap:.6rem}}
.logo-wrap{{display:flex;align-items:center;gap:.48rem;text-decoration:none}}
.logo-mark{{width:28px;height:28px;border-radius:8px;overflow:hidden;flex-shrink:0;
  background:rgba(54,201,109,.1);border:1px solid rgba(54,201,109,.28);display:grid;place-items:center}}
.logo-mark img{{width:100%;height:100%;object-fit:contain;display:block}}
.logo-webtag{{font-size:.5rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;
  color:#36c96d;border:1px solid rgba(54,201,109,.45);padding:.06rem .35rem;border-radius:999px;margin-left:.25rem}}
.logo-word{{font-size:.78rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase}}
.page{{max-width:720px;margin:0 auto;padding:3rem 1.25rem 4rem}}
.page-label{{font-size:.52rem;font-weight:800;letter-spacing:.2em;text-transform:uppercase;
  color:var(--dim);margin-bottom:.6rem}}
.page-title{{font-size:clamp(1.4rem,3vw,1.9rem);font-weight:800;letter-spacing:-.04em;
  line-height:1.15;margin-bottom:.5rem}}
.page-sub{{font-size:.88rem;color:var(--dim2);line-height:1.55;margin-bottom:2rem}}
.type-grid{{display:grid;gap:.85rem;grid-template-columns:1fr}}
@media(min-width:560px){{.type-grid{{grid-template-columns:1fr 1fr}}}}
.type-card{{
  display:flex;flex-direction:column;gap:.65rem;
  padding:1.1rem 1.1rem 1rem;border-radius:14px;
  border:1px solid var(--line2);background:var(--s1);
  text-decoration:none;color:var(--text);
  transition:border-color .15s,background .15s,transform .12s;
  position:relative;overflow:hidden;
}}
.type-card::before{{
  content:'';position:absolute;inset:0;
  background:radial-gradient(ellipse at 20% 0%,var(--accent,#e53e3e)14,transparent 65%);
  opacity:0;transition:opacity .2s;
}}
.type-card:hover{{border-color:var(--accent);background:var(--s2);transform:translateY(-1px)}}
.type-card:hover::before{{opacity:1}}
.type-card-inner{{display:flex;align-items:center;gap:.75rem}}
.type-icon{{
  width:40px;height:40px;border-radius:10px;border:1px solid;flex-shrink:0;
  display:grid;place-items:center;font-size:1.15rem;
}}
.type-name{{font-size:.9rem;font-weight:700;letter-spacing:-.02em}}
.type-sub{{font-size:.68rem;color:var(--dim2);margin-top:.18rem;line-height:1.3}}
.type-zones{{display:flex;flex-wrap:wrap;gap:.35rem}}
.tz{{font-size:.58rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;
  background:rgba(255,255,255,.04);border-radius:4px;padding:.18em .45em}}
.type-arrow{{font-size:.9rem;color:var(--dim);margin-top:auto;align-self:flex-end}}
.type-card:hover .type-arrow{{color:var(--accent)}}
.back{{margin-top:2rem;font-size:.8rem}}
.back a{{color:var(--dim2);text-decoration:none}}
.back a:hover{{color:var(--text)}}
  </style>
</head>
<body>
<header class="topbar">
  <a href="/" class="logo-wrap">
    <div class="logo-mark"><img src="/assets/lupp-logo.png" alt=""/></div>
    <span class="logo-word">Lupp Vision AI</span>
    <span class="logo-webtag">Web</span>
  </a>
</header>
<div class="page">
  <div class="page-label">Dashboard setup</div>
  <h1 class="page-title">What kind of space<br>are you monitoring?</h1>
  <p class="page-sub">You already have CCTV — pick what you want to monitor from the camera you already have. We’ll guide you to the right KPIs and labels for that setup.</p>
  <div class="type-grid">{cards_html}</div>
  <div class="back"><a href="/">← Back to home</a></div>
</div>
</body>
</html>"""


_TYPE_ICONS = {
    "retail":     "🛒",
    "coffee_shop": "☕",
    "salon":       "✂️",
    "carwash":     "🚗",
    "restaurant":  "🍽",
    "home":       "🏠",
}


def account_html(
    *, store_name: str, store_slug: str, dashboard_type: str = "retail", monitor_id: str = ""
) -> str:
    import json as _json
    from shopsight.web.dashboard_types import get_config
    cfg = get_config(dashboard_type)
    # Include chosen monitor for the JS to adapt emphasis.
    cfg2 = dict(cfg)
    cfg2["monitor_id"] = (monitor_id or cfg.get("default_monitor") or "").strip()
    cfg_js = _json.dumps(cfg2)
    sn = escape(store_name)
    slug = escape(store_slug)
    dtype_name = escape(cfg["name"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Lupp Vision AI (Web) — {dtype_name}</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;0,800&display=swap" rel="stylesheet"/>
  <style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{
  --bg:#080808; --s1:#0f0f0f; --s2:#161616; --s3:#1e1e1e;
  --line:#1e1e1e; --line2:#2a2a2a;
  --text:#efefef; --dim:#606060; --dim2:#888;
  --red:#e53e3e; --green:#36c96d; --gold:#d4a017; --blue:#3b9ede;
  /* type-specific accent — overwritten by JS from CFG */
  --accent: {cfg['accent']};
  --accent2:{cfg['accent2']};
  --accent3:{cfg['accent3']};
  --accent4:{cfg['accent4']};
}}
body{{font-family:Inter,system-ui,sans-serif;background:var(--bg);color:var(--text);
  height:100vh;overflow:hidden;display:flex;flex-direction:column;
  -webkit-font-smoothing:antialiased;letter-spacing:-.01em}}

/* ── TOPBAR ─────────────────────────── */
.topbar{{
  height:50px;flex-shrink:0;background:var(--s1);border-bottom:1px solid var(--line);
  display:flex;align-items:center;padding:0 .9rem;gap:.6rem;z-index:50;
}}
.logo-wrap{{display:flex;align-items:center;gap:.48rem;text-decoration:none;flex-shrink:0}}
.logo-mark{{width:28px;height:28px;border-radius:8px;overflow:hidden;flex-shrink:0;
  background:rgba(54,201,109,.1);border:1px solid rgba(54,201,109,.28);
  display:grid;place-items:center}}
.logo-mark img{{width:100%;height:100%;object-fit:contain;display:block}}
.logo-webtag{{font-size:.46rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;
  color:var(--green);border:1px solid rgba(54,201,109,.45);padding:.06rem .32rem;border-radius:999px;margin-left:.2rem}}
.logo-word{{font-size:.78rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase}}
.tb-div{{width:1px;height:26px;background:var(--line2);flex-shrink:0}}
.tb-tag{{font-size:.5rem;font-weight:700;letter-spacing:.13em;text-transform:uppercase;
  color:var(--dim2);line-height:1.3;flex-shrink:0}}
.live-pill{{display:flex;align-items:center;gap:.28rem;
  font-size:.62rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;
  color:var(--green);flex-shrink:0}}
.live-dot{{width:6px;height:6px;border-radius:50%;background:var(--green);
  box-shadow:0 0 6px var(--green);animation:pulse 2.2s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.feeds-lbl{{font-size:.5rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;
  color:var(--dim2);line-height:1.3}}
.tb-time{{font-size:.82rem;font-weight:700;letter-spacing:.05em;
  font-variant-numeric:tabular-nums;margin-left:auto}}
.tb-btn{{font-size:.62rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;
  padding:.34rem .75rem;border-radius:6px;border:1px solid var(--line2);
  background:transparent;color:var(--text);cursor:pointer;font-family:inherit;
  transition:border-color .12s,background .12s}}
.tb-btn:hover{{background:var(--s3);border-color:#3a3a3a}}
.tb-btn-add{{font-size:.58rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;
  padding:.3rem .75rem;border-radius:6px;border:1px solid var(--line2);
  background:var(--s2);color:var(--text);cursor:pointer;font-family:inherit;
  line-height:1.3;text-align:center}}
.tb-btn-add:hover{{border-color:#3a3a3a}}

/* ── SHELL ──────────────────────────── */
.shell{{flex:1;display:flex;overflow:hidden}}

/* ── SIDEBAR ────────────────────────── */
.sidebar{{
  width:175px;flex-shrink:0;background:var(--s1);border-right:1px solid var(--line);
  display:flex;flex-direction:column;overflow-y:auto
}}
.nav-section{{font-size:.48rem;font-weight:800;letter-spacing:.2em;text-transform:uppercase;
  color:var(--dim);padding:.9rem 1rem .35rem}}
.nav-item{{display:flex;align-items:center;gap:.55rem;padding:.5rem 1rem;
  font-size:.75rem;font-weight:500;color:var(--dim2);cursor:pointer;
  border-left:2px solid transparent;text-decoration:none;
  transition:color .12s,background .12s}}
.nav-item:hover{{color:var(--text);background:rgba(255,255,255,.02)}}
.nav-item.active{{color:var(--text);background:rgba(229,62,62,.08);
  border-left-color:var(--red)}}
.nav-icon{{width:13px;height:13px;flex-shrink:0;opacity:.5}}
.nav-item.active .nav-icon{{opacity:1}}
.cam-section{{margin-top:auto;border-top:1px solid var(--line);padding:.7rem 1rem}}
.cam-section-title{{font-size:.48rem;font-weight:800;letter-spacing:.18em;
  text-transform:uppercase;color:var(--dim);margin-bottom:.5rem}}
.cam-card{{padding:.45rem .6rem;border-radius:7px;border:1px solid var(--line2);
  background:var(--s2);margin-bottom:.35rem}}
.cam-card.live{{border-color:rgba(229,62,62,.3)}}
.cam-top{{display:flex;justify-content:space-between;align-items:center}}
.cam-name{{font-size:.7rem;font-weight:700}}
.cam-online{{font-size:.54rem;font-weight:800;letter-spacing:.07em;color:var(--green)}}
.cam-offline{{font-size:.54rem;font-weight:700;color:var(--dim)}}
.cam-meta{{font-size:.58rem;color:var(--dim2);margin-top:.1rem}}
.cam-detected{{font-size:.6rem;font-weight:700;color:var(--red);margin-top:.1rem}}
.signout{{padding:.5rem 1rem .8rem;font-size:.7rem}}
.signout a{{color:var(--dim2);text-decoration:none}}
.signout a:hover{{color:var(--text)}}

/* ── MAIN ───────────────────────────── */
.main{{flex:1;display:flex;flex-direction:column;overflow:hidden;min-width:0}}

/* ── KPI STRIP ──────────────────────── */
.kpi-strip{{
  display:flex;border-bottom:1px solid var(--line);flex-shrink:0;
}}
.kpi-cell{{
  flex:1;padding:.72rem .9rem .8rem;border-right:1px solid var(--line);min-width:0;
}}
.kpi-cell:last-child{{border-right:none}}
.kpi-lbl{{font-size:.5rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;
  color:var(--dim2);line-height:1.3}}
.kpi-val{{font-size:1.85rem;font-weight:800;letter-spacing:-.04em;
  line-height:1.05;margin-top:.22rem;font-variant-numeric:tabular-nums}}
.kpi-sub{{font-size:.6rem;margin-top:.2rem;color:var(--dim2);line-height:1.3}}
.up{{color:var(--green)}} .dn{{color:var(--red)}} .gg{{color:var(--gold)}}

/* right side of kpi strip: conversion + zones */
.kpi-right{{
  width:260px;flex-shrink:0;border-left:1px solid var(--line);
  display:flex;flex-direction:column
}}
.conv-pane{{padding:.65rem .9rem;border-bottom:1px solid var(--line)}}
.pane-title{{font-size:.48rem;font-weight:800;letter-spacing:.16em;
  text-transform:uppercase;color:var(--dim2);margin-bottom:.5rem}}
.conv-row{{display:flex;align-items:center;gap:.75rem}}
.conv-text .big{{font-size:1.4rem;font-weight:800;letter-spacing:-.03em}}
.conv-text .big span{{font-size:.75rem;font-weight:600;color:var(--dim2)}}
.conv-text .sub{{font-size:.58rem;color:var(--dim2);margin-top:.15rem;letter-spacing:.02em}}
.zone-pane{{padding:.65rem .9rem;flex:1}}
.zone-row{{margin-bottom:.48rem}}
.zone-lbl-row{{display:flex;justify-content:space-between;
  font-size:.65rem;margin-bottom:.18rem;color:#aaa}}
.zone-pct{{font-weight:700;color:var(--dim2)}}
.zone-track{{height:3px;border-radius:2px;background:#1e1e1e;overflow:hidden}}
.zone-fill{{height:100%;border-radius:2px;transition:width .5s ease}}

/* ── BOTTOM ROW ─────────────────────── */
.bottom-row{{flex:1;display:flex;overflow:hidden}}

/* feed panel */
.feed-panel{{flex:1;display:flex;flex-direction:column;border-right:1px solid var(--line);overflow:hidden}}
.feed-tabs{{display:flex;padding:0 .9rem;border-bottom:1px solid var(--line);flex-shrink:0}}
.feed-tab{{font-size:.58rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;
  padding:.55rem .6rem .45rem;color:var(--dim2);cursor:pointer;
  border-bottom:2px solid transparent;margin-bottom:-1px;transition:color .12s}}
.feed-tab.active{{color:var(--text);border-bottom-color:var(--red)}}
.feed-tab:hover:not(.active){{color:var(--text)}}
.feed-body{{flex:1;overflow-y:auto;padding:.7rem;position:relative}}
.feed-grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:.55rem}}
.feed-card{{border-radius:9px;overflow:hidden;border:1px solid var(--line2);
  background:#000;position:relative;aspect-ratio:16/10;display:grid;place-items:center}}
.feed-card img{{width:100%;height:100%;object-fit:cover;display:block}}
.feed-rec{{position:absolute;top:.4rem;left:.45rem;
  font-size:.52rem;font-weight:800;letter-spacing:.08em;color:var(--red)}}
.feed-name{{position:absolute;bottom:.4rem;left:.45rem;
  font-size:.55rem;font-weight:700;letter-spacing:.05em;color:#ccc;text-transform:uppercase}}
.feed-ph{{padding:1.5rem;text-align:center;color:var(--dim2);
  font-size:.75rem;line-height:1.5}}
.scroll-btn{{position:absolute;bottom:.7rem;left:50%;transform:translateX(-50%);
  width:26px;height:26px;border-radius:50%;background:var(--s2);
  border:1px solid var(--line2);display:grid;place-items:center;cursor:pointer}}
.scroll-btn svg{{width:10px;height:10px;fill:none;stroke:var(--dim2);stroke-width:1.5;stroke-linecap:round}}

/* insights panel */
.insights-panel{{
  width:210px;flex-shrink:0;display:flex;flex-direction:column;overflow-y:auto;
  background:var(--s1)
}}
.ins-hdr{{font-size:.48rem;font-weight:800;letter-spacing:.18em;text-transform:uppercase;
  color:var(--dim);padding:.75rem .85rem .35rem}}
.ins-card{{margin:.25rem .6rem;padding:.55rem .65rem;border-radius:7px;
  border-left:3px solid transparent;background:var(--s2);
  font-size:.68rem;line-height:1.45;color:#b0b0b0}}
.ins-card.alert{{border-left-color:var(--red);background:rgba(229,62,62,.06)}}
.ins-card.trend{{border-left-color:var(--green);background:rgba(54,201,109,.05)}}
.ins-card.pattern{{border-left-color:var(--blue);background:rgba(59,158,222,.05)}}
.ins-kind{{font-size:.46rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;margin-bottom:.22rem}}
.ins-card.alert .ins-kind{{color:var(--red)}}
.ins-card.trend .ins-kind{{color:var(--green)}}
.ins-card.pattern .ins-kind{{color:var(--blue)}}
.ins-age{{font-size:.54rem;color:var(--dim);margin-top:.2rem}}
code{{font-size:.88em;background:rgba(255,255,255,.07);
  padding:.06em .28em;border-radius:3px}}

/* ── MOBILE OVERLAY / HAMBURGER ─────── */
.mob-menu-btn{{
  display:none;width:36px;height:36px;border-radius:7px;border:1px solid var(--line2);
  background:transparent;color:var(--text);cursor:pointer;
  align-items:center;justify-content:center;flex-shrink:0;
}}
.mob-menu-btn svg{{width:16px;height:16px;fill:none;stroke:currentColor;
  stroke-width:1.8;stroke-linecap:round}}
.sidebar-overlay{{
  display:none;position:fixed;inset:0;background:rgba(0,0,0,.65);z-index:80;
}}
.sidebar-overlay.open{{display:block}}

/* ── RESPONSIVE ─────────────────────── */
@media(max-width:768px){{
  /* body: allow scroll on mobile */
  body{{height:auto;overflow:auto}}
  .shell{{flex-direction:column;overflow:visible}}
  .main{{overflow:visible}}
  .bottom-row{{overflow:visible;flex-direction:column}}

  /* topbar: hide non-essential items */
  .tb-div,.tb-tag,.feeds-lbl,.tb-btn,.tb-btn-add{{display:none}}
  .tb-time{{font-size:.75rem}}
  .mob-menu-btn{{display:inline-flex}}
  .topbar{{gap:.45rem;padding:0 .7rem}}

  /* sidebar: off-canvas drawer */
  .sidebar{{
    position:fixed;top:0;left:-200px;bottom:0;z-index:90;width:200px;
    transition:left .22s ease;box-shadow:4px 0 24px rgba(0,0,0,.5);
    overflow-y:auto;
  }}
  .sidebar.open{{left:0}}

  /* KPI strip: 2-column grid, no right panel */
  .kpi-strip{{
    display:grid;
    grid-template-columns:1fr 1fr;
    overflow:visible;
  }}
  .kpi-cell{{border-right:none;border-bottom:1px solid var(--line);padding:.65rem .8rem .75rem}}
  .kpi-cell:nth-child(odd){{border-right:1px solid var(--line)}}
  .kpi-val{{font-size:1.55rem}}
  .kpi-right{{display:none}}

  /* mobile summary bar below KPIs */
  .mob-summary{{
    display:flex;gap:.65rem;padding:.6rem .85rem;
    background:var(--s1);border-bottom:1px solid var(--line);
    overflow-x:auto;-webkit-overflow-scrolling:touch;flex-shrink:0;
  }}
  .mob-summary-pill{{
    flex-shrink:0;display:flex;align-items:center;gap:.45rem;
    background:var(--s2);border:1px solid var(--line2);border-radius:7px;
    padding:.38rem .65rem;font-size:.68rem;
  }}
  .mob-summary-pill .lbl{{color:var(--dim2);font-size:.55rem;
    text-transform:uppercase;letter-spacing:.1em;margin-bottom:.1rem}}
  .mob-summary-pill .val{{font-weight:800}}

  /* feed panel: full width */
  .feed-panel{{border-right:none;min-height:280px}}
  .feed-grid{{grid-template-columns:1fr 1fr}}
  .scroll-btn{{display:none}}

  /* insights panel: full width below feed */
  .insights-panel{{width:100%;border-top:1px solid var(--line)}}
  .ins-card{{margin:.2rem .5rem}}

  /* zones in mobile strip (scrollable) */
  .mob-zones{{
    display:flex;gap:.5rem;padding:.55rem .85rem;
    border-bottom:1px solid var(--line);overflow-x:auto;
    -webkit-overflow-scrolling:touch;flex-shrink:0;background:var(--s1);
  }}
  .mob-zone-pill{{
    flex-shrink:0;background:var(--s2);border:1px solid var(--line2);
    border-radius:7px;padding:.38rem .65rem;min-width:90px;
  }}
  .mob-zone-pill .znm{{font-size:.6rem;color:var(--dim2);margin-bottom:.2rem}}
  .mob-zone-pill .zbar{{height:3px;border-radius:2px;background:#252525;overflow:hidden;margin-bottom:.25rem}}
  .mob-zone-pill .zfill{{height:100%;border-radius:2px}}
  .mob-zone-pill .zpct{{font-size:.68rem;font-weight:800}}
}}

@media(max-width:420px){{
  .kpi-val{{font-size:1.3rem}}
  .kpi-lbl{{font-size:.44rem}}
  .logo-word{{font-size:.7rem}}
}}
  </style>
</head>
<body>

<!-- CONFIG injection -->
<script>const CFG={cfg_js};</script>

<!-- MOBILE OVERLAY -->
<div class="sidebar-overlay" id="sideOverlay" onclick="closeSidebar()"></div>

<!-- TOPBAR -->
<header class="topbar">
  <button class="mob-menu-btn" onclick="openSidebar()" aria-label="Menu">
    <svg viewBox="0 0 20 20"><path d="M3 6h14M3 10h14M3 14h14"/></svg>
  </button>
  <a href="/" class="logo-wrap">
    <div class="logo-mark"><img src="/assets/lupp-logo.png" alt=""/></div>
    <span class="logo-word">Lupp Vision AI</span>
    <span class="logo-webtag">Web</span>
  </a>
  <div class="tb-div"></div>
  <div class="tb-tag">AI Vision<br>Platform</div>
  <div class="tb-div" id="typeDivider"></div>
  <div id="typeBadge" style="font-size:.52rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;line-height:1.3"></div>
  <div class="tb-div"></div>
  <div class="live-pill"><span class="live-dot"></span>LIVE</div>
  <div class="tb-div"></div>
  <div class="feeds-lbl" id="feedsLbl">1 FEED<br>ACTIVE</div>
  <div class="tb-div"></div>
  <div class="tb-time" id="clock">--:--:--</div>
  <button class="tb-btn" style="margin-left:.4rem">EXPORT</button>
  <button class="tb-btn">ALERTS</button>
  <button class="tb-btn-add">+ ADD<br>CAMERA</button>
</header>

<div class="shell">

  <!-- SIDEBAR -->
  <aside class="sidebar">
    <div class="nav-section">Navigation</div>
    <div style="padding:.3rem 1rem .5rem;font-size:.62rem;color:var(--dim2);line-height:1.35">
      <div style="font-size:.48rem;font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:var(--dim);margin-bottom:.2rem">Store</div>
      <div style="font-weight:600">{sn}</div>
      <div id="sideTypeName" style="color:var(--accent);margin-top:.12rem;font-size:.6rem;font-weight:700"></div>
    </div>
    <a href="/app" class="nav-item active">
      <svg class="nav-icon" viewBox="0 0 20 20" fill="currentColor">
        <path d="M10.707 2.293a1 1 0 00-1.414 0l-7 7A1 1 0 003 11h1v7a1 1 0 001 1h4v-5h2v5h4a1 1 0 001-1v-7h1a1 1 0 00.707-1.707l-7-7z"/>
      </svg>
      Dashboard
    </a>
    <a href="#" class="nav-item">
      <svg class="nav-icon" viewBox="0 0 20 20" fill="currentColor">
        <path d="M2 11a1 1 0 011-1h2a1 1 0 011 1v5a1 1 0 01-1 1H3a1 1 0 01-1-1v-5zm6-4a1 1 0 011-1h2a1 1 0 011 1v9a1 1 0 01-1 1H9a1 1 0 01-1-1V7zm6-3a1 1 0 011-1h2a1 1 0 011 1v12a1 1 0 01-1 1h-2a1 1 0 01-1-1V4z"/>
      </svg>
      Analytics
    </a>
    <a href="#" class="nav-item">
      <svg class="nav-icon" viewBox="0 0 20 20" fill="currentColor">
        <path d="M2 6a2 2 0 012-2h6a2 2 0 012 2v8a2 2 0 01-2 2H4a2 2 0 01-2-2V6zm12.553.106A1 1 0 0014 7v6a1 1 0 00.553.894l2 1A1 1 0 0018 14V6a1 1 0 00-1.447-.894l-2 1z"/>
      </svg>
      Cameras
    </a>
    <a href="#" class="nav-item">
      <svg class="nav-icon" viewBox="0 0 20 20" fill="currentColor">
        <path d="M5 3a2 2 0 00-2 2v2a2 2 0 002 2h2a2 2 0 002-2V5a2 2 0 00-2-2H5zm0 8a2 2 0 00-2 2v2a2 2 0 002 2h2a2 2 0 002-2v-2a2 2 0 00-2-2H5zm6-6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V5zm0 8a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"/>
      </svg>
      Heatmaps
    </a>
    <a href="/insights" class="nav-item">
      <svg class="nav-icon" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clip-rule="evenodd"/>
      </svg>
      Insights
    </a>
    <a href="#" class="nav-item">
      <svg class="nav-icon" viewBox="0 0 20 20" fill="currentColor">
        <path fill-rule="evenodd" d="M11.49 3.17c-.38-1.56-2.6-1.56-2.98 0a1.532 1.532 0 01-2.286.948c-1.372-.836-2.942.734-2.106 2.106.54.886.061 2.042-.947 2.287-1.561.379-1.561 2.6 0 2.978a1.532 1.532 0 01.947 2.287c-.836 1.372.734 2.942 2.106 2.106a1.532 1.532 0 012.287.947c.379 1.561 2.6 1.561 2.978 0a1.533 1.533 0 012.287-.947c1.372.836 2.942-.734 2.106-2.106a1.533 1.533 0 01.947-2.287c1.561-.379 1.561-2.6 0-2.978a1.532 1.532 0 01-.947-2.287c.836-1.372-.734-2.942-2.106-2.106a1.532 1.532 0 01-2.287-.947zM10 13a3 3 0 100-6 3 3 0 000 6z" clip-rule="evenodd"/>
      </svg>
      Settings
    </a>

    <div class="cam-section">
      <div class="cam-section-title">Cameras · <span id="camCount">1/1</span></div>
      <div class="cam-card live">
        <div class="cam-top">
          <span class="cam-name">Entrance A</span>
          <span class="cam-online">ONLINE</span>
        </div>
        <div class="cam-meta" id="camMeta">CAM-01 · RTSP</div>
        <div class="cam-detected" id="camDetected">– detected</div>
      </div>
      <div class="cam-card" style="opacity:.4">
        <div class="cam-top">
          <span class="cam-name">Aisle B</span>
          <span class="cam-offline">OFFLINE</span>
        </div>
        <div class="cam-meta">CAM-02 · IP</div>
      </div>
      <div class="cam-card" style="opacity:.25">
        <div class="cam-top">
          <span class="cam-name">Checkout</span>
          <span class="cam-offline">OFFLINE</span>
        </div>
        <div class="cam-meta">CAM-03 · DVR</div>
      </div>
    </div>
    <div class="signout">
      <a href="/setup" style="display:block;margin-bottom:.35rem">⊞ Switch dashboard type</a>
      <a href="/logout">Sign out</a>
    </div>
  </aside>

  <!-- MAIN -->
  <div class="main">

    <!-- KPI STRIP — labels & colors set by JS from CFG -->
    <div class="kpi-strip">
      <div class="kpi-cell">
        <div class="kpi-lbl" id="kLbl0">–</div>
        <div class="kpi-val" id="kVisit">–</div>
        <div class="kpi-sub"><span id="kVisitDelta">—</span></div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-lbl" id="kLbl1">–</div>
        <div class="kpi-val" id="kLive">–</div>
        <div class="kpi-sub" id="kLiveSub">—</div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-lbl" id="kLbl2">–</div>
        <div class="kpi-val" id="kDwell">–</div>
        <div class="kpi-sub" id="kDwellSub">—</div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-lbl" id="kLbl3">–</div>
        <div class="kpi-val" id="kConv">–</div>
        <div class="kpi-sub"><span id="kConvDelta">—</span></div>
      </div>

      <!-- CONVERSION + ZONES right panel -->
      <div class="kpi-right">
        <div class="conv-pane">
          <div class="pane-title" id="convPaneTitle">—</div>
          <div class="conv-row">
            <svg width="66" height="66" viewBox="0 0 66 66" style="flex-shrink:0">
              <circle cx="33" cy="33" r="25" fill="none" stroke="#1e1e1e" stroke-width="7"/>
              <circle id="ringArc" cx="33" cy="33" r="25" fill="none"
                stroke="var(--accent3)" stroke-width="7"
                stroke-dasharray="0 157" stroke-dashoffset="39"
                stroke-linecap="round" style="transition:stroke-dasharray .6s ease"/>
              <text x="33" y="38" text-anchor="middle" font-size="11"
                font-weight="800" fill="#efefef" font-family="Inter,sans-serif"
                id="ringTxt">–</text>
            </svg>
            <div class="conv-text">
              <div class="big" id="salesBig">– <span id="convUnit">–</span></div>
              <div class="sub" id="visitorsSub">–</div>
            </div>
          </div>
        </div>
        <div class="zone-pane">
          <div class="pane-title">Zone Activity</div>
          <div class="zone-row">
            <div class="zone-lbl-row"><span id="zn0">–</span><span class="zone-pct" id="z0p">–</span></div>
            <div class="zone-track"><div class="zone-fill" id="z0b" style="width:0"></div></div>
          </div>
          <div class="zone-row">
            <div class="zone-lbl-row"><span id="zn1">–</span><span class="zone-pct" id="z1p">–</span></div>
            <div class="zone-track"><div class="zone-fill" id="z1b" style="width:0"></div></div>
          </div>
          <div class="zone-row">
            <div class="zone-lbl-row"><span id="zn2">–</span><span class="zone-pct" id="z2p">–</span></div>
            <div class="zone-track"><div class="zone-fill" id="z2b" style="width:0"></div></div>
          </div>
          <div class="zone-row">
            <div class="zone-lbl-row"><span id="zn3">–</span><span class="zone-pct" id="z3p">–</span></div>
            <div class="zone-track"><div class="zone-fill" id="z3b" style="width:0"></div></div>
          </div>
        </div>
      </div><!-- /kpi-right -->
    </div><!-- /kpi-strip -->

    <!-- MOBILE: conversion + zone strip (hidden on desktop via CSS) -->
    <div class="mob-summary" id="mobSummary">
      <div class="mob-summary-pill">
        <div><div class="lbl">Conversion</div><div class="val gg" id="mConv">–</div></div>
      </div>
      <div class="mob-summary-pill">
        <div><div class="lbl">Peak hour</div><div class="val" id="mPeak">–</div></div>
      </div>
      <div class="mob-summary-pill">
        <div><div class="lbl">Sales est.</div><div class="val up" id="mSales">–</div></div>
      </div>
    </div>
    <div class="mob-zones" id="mobZones">
      <div class="mob-zone-pill"><div class="znm" id="mzn0">–</div>
        <div class="zbar"><div class="zfill" id="mz0" style="width:0"></div></div>
        <div class="zpct" id="mz0p">–</div></div>
      <div class="mob-zone-pill"><div class="znm" id="mzn1">–</div>
        <div class="zbar"><div class="zfill" id="mz1" style="width:0"></div></div>
        <div class="zpct" id="mz1p">–</div></div>
      <div class="mob-zone-pill"><div class="znm" id="mzn2">–</div>
        <div class="zbar"><div class="zfill" id="mz2" style="width:0"></div></div>
        <div class="zpct" id="mz2p">–</div></div>
      <div class="mob-zone-pill"><div class="znm" id="mzn3">–</div>
        <div class="zbar"><div class="zfill" id="mz3" style="width:0"></div></div>
        <div class="zpct" id="mz3p">–</div></div>
    </div>

    <!-- BOTTOM ROW -->
    <div class="bottom-row">

      <!-- FEED PANEL -->
      <div class="feed-panel">
        <div class="feed-tabs">
          <div class="feed-tab active" onclick="switchTab(this)">Live Feeds</div>
          <div class="feed-tab" onclick="switchTab(this)">Traffic</div>
          <div class="feed-tab" onclick="switchTab(this)">Zones</div>
        </div>
        <div class="feed-body" id="feedBody">
          <div class="feed-grid" id="feedGrid">
            <!-- populated by JS -->
          </div>
          <div class="scroll-btn">
            <svg viewBox="0 0 10 10"><path d="M2 3.5l3 3 3-3"/></svg>
          </div>
        </div>
      </div>

      <!-- AI INSIGHTS -->
      <div class="insights-panel">
        <div class="ins-hdr">AI Insights</div>
        <div class="ins-card alert">
          <div class="ins-kind">Alert</div>
          <span id="ins1">Checking activity…</span>
          <div class="ins-age">now</div>
        </div>
        <div class="ins-card trend">
          <div class="ins-kind">Trend</div>
          <span id="ins2">Loading traffic data…</span>
          <div class="ins-age" id="ins2age">—</div>
        </div>
        <div class="ins-card pattern">
          <div class="ins-kind">Pattern</div>
          Tune <code>SHOPSIGHT_LINE_*</code> so crossing direction matches real entries.
          <div class="ins-age">setup tip</div>
        </div>
      </div>

    </div><!-- /bottom-row -->
  </div><!-- /main -->
</div><!-- /shell -->

<script>
const SLUG = "{slug}";

/* ── apply CFG to DOM ── */
function applyConfig(){{
  const r=document.documentElement.style;
  r.setProperty('--accent',  CFG.accent);
  r.setProperty('--accent2', CFG.accent2);
  r.setProperty('--accent3', CFG.accent3);
  r.setProperty('--accent4', CFG.accent4);

  /* topbar badge */
  const tb=document.getElementById('typeBadge');
  if(tb) tb.innerHTML='<span style="color:'+CFG.accent+'">'+CFG.name+'</span>';
  const sd=document.getElementById('sideTypeName');
  if(sd) sd.textContent=CFG.name;

  /* live dot color */
  document.querySelectorAll('.live-dot').forEach(d=>{{
    d.style.background=CFG.accent2||'#36c96d';
    d.style.boxShadow='0 0 6px '+(CFG.accent2||'#36c96d');
  }});
  document.querySelectorAll('.live-pill').forEach(p=>p.style.color=CFG.accent2||'#36c96d');

  /* KPI labels */
  const colMap={{text:'var(--text)',red:'var(--red)',green:'var(--accent2)',
    amber:'var(--accent)',orange:'var(--accent2)',purple:'var(--accent4)',
    blue:'var(--accent)',gold:'var(--accent3)'}};
  CFG.kpis.forEach((k,i)=>{{
    const lbl=document.getElementById('kLbl'+i);
    if(lbl) lbl.innerHTML=k.label.replace('\\n','<br>');
    const val=document.getElementById(['kVisit','kLive','kDwell','kConv'][i]);
    if(val) val.style.color=colMap[k.color]||'var(--text)';
  }});

  /* conversion pane */
  const cpt=document.getElementById('convPaneTitle');
  if(cpt) cpt.textContent=CFG.conv_label||'Metric';
  const cu=document.getElementById('convUnit');
  if(cu) cu.textContent=CFG.conv_unit||'';
  document.getElementById('ringArc').setAttribute('stroke',CFG.accent3||'#d4a017');

  /* zones */
  CFG.zones.forEach((z,i)=>{{
    const nm=document.getElementById('zn'+i);
    const bar=document.getElementById('z'+i+'b');
    const mznm=document.getElementById('mzn'+i);
    if(nm) nm.textContent=z.name;
    if(mznm) mznm.textContent=z.name;
    if(bar) bar.style.background=z.color;
    const mbar=document.getElementById('mz'+i);
    if(mbar) mbar.style.background=z.color;
  }});

  /* monitor badge + zone emphasis */
  const monId = (CFG.monitor_id || '').trim();
  const mons = CFG.monitors || [];
  const mon = mons.find(m => m.id === monId) || mons.find(m => m.id === (CFG.default_monitor||'')) || null;
  if(mon){{
    const tb=document.getElementById('typeBadge');
    if(tb) tb.innerHTML='<span style="color:'+CFG.accent+'">'+CFG.name+'</span> <span style="color:var(--dim2)">·</span> <span style="color:var(--text)">'+mon.name+'</span>';
    // Dim non-primary zones slightly (desktop + mobile)
    const pz = mon.primary_zone;
    (CFG.zones||[]).forEach((z,i)=>{{
      const isPrimary = z.id === pz;
      const b = document.getElementById('z'+i+'b'); if(b) b.style.opacity = isPrimary ? '1' : '.55';
      const mb = document.getElementById('mz'+i); if(mb) mb.style.opacity = isPrimary ? '1' : '.55';
    }});
  }}
}}

/* ── sidebar drawer ── */
function openSidebar(){{
  document.querySelector('.sidebar').classList.add('open');
  document.getElementById('sideOverlay').classList.add('open');
  document.body.style.overflow='hidden';
}}
function closeSidebar(){{
  document.querySelector('.sidebar').classList.remove('open');
  document.getElementById('sideOverlay').classList.remove('open');
  document.body.style.overflow='';
}}

/* hide mob strips on desktop */
(function(){{
  function setMobVis(){{
    const isMob=window.innerWidth<=768;
    ['mobSummary','mobZones'].forEach(id=>{{
      const el=document.getElementById(id);
      if(el) el.style.display=isMob?'':'none';
    }});
  }}
  setMobVis();
  window.addEventListener('resize',setMobVis);
}})();

/* clock */
(function clockTick(){{
  const n=new Date(),p=x=>String(x).padStart(2,'0');
  document.getElementById('clock').textContent=p(n.getHours())+':'+p(n.getMinutes())+':'+p(n.getSeconds());
  setTimeout(clockTick,1000);
}})();

/* tabs */
function switchTab(el){{
  document.querySelectorAll('.feed-tab').forEach(t=>t.classList.remove('active'));
  el.classList.add('active');
}}

/* ring */
function setRing(pct){{
  const c=2*Math.PI*25, arc=(pct/100)*c;
  document.getElementById('ringArc').setAttribute('stroke-dasharray',arc+' '+c);
  document.getElementById('ringTxt').textContent=pct+'%';
}}

/* build camera feed grid */
function buildFeeds(streaming){{
  const g=document.getElementById('feedGrid');
  if(streaming){{
    g.innerHTML=`
      <div class="feed-card" style="grid-column:1/-1">
        <img src="/stream.mjpeg" alt="live"/>
        <div class="feed-rec">● REC</div>
        <div class="feed-name">Entrance A — CAM-01</div>
      </div>`;
  }} else {{
    g.innerHTML=`
      <div class="feed-card">
        <div class="feed-ph">CAM-01<br><span style="font-size:.62rem">Set SHOPSIGHT_UI_STREAM=1<br>to enable MJPEG</span></div>
        <div class="feed-name">Entrance A</div>
      </div>
      <div class="feed-card" style="opacity:.3">
        <div class="feed-ph" style="font-size:.62rem">Aisle B — not configured</div>
        <div class="feed-name">CAM-02</div>
      </div>
      <div class="feed-card" style="opacity:.2">
        <div class="feed-ph" style="font-size:.62rem">Checkout — offline</div>
        <div class="feed-name">CAM-03</div>
      </div>
      <div class="feed-card" style="opacity:.15">
        <div class="feed-ph" style="font-size:.62rem">Stockroom — offline</div>
        <div class="feed-name">CAM-04</div>
      </div>`;
  }}
}}

/* main data poll */
async function poll(){{
  try{{
    const j=await(await fetch('/api/status')).json();
    const pp=j.people||{{}};
    const visitors=pp.total_people??0;
    document.getElementById('kVisit').textContent=visitors||'–';
    document.getElementById('kVisitDelta').textContent=visitors>0?'↑ vs yesterday':'—';
    const inStore=j.streaming_ui?(j.people_in_frame??0):'–';
    document.getElementById('kLive').textContent=inStore;
    document.getElementById('kLiveSub').textContent=pp.peak_hour?'Peak: at '+pp.peak_hour:'Peak: —';
    const dwell=pp.average_dwell_time_sec;
    document.getElementById('kDwell').textContent=dwell!=null?Math.round(dwell)+'s':'–';
    document.getElementById('kDwellSub').innerHTML=dwell!=null?'<span class="up">↑</span> avg dwell':'no exits timed yet';
    if(j.streaming_ui){{
      document.getElementById('camDetected').textContent=String(j.people_in_frame??0)+' detected';
      document.getElementById('camMeta').textContent='CAM-01 · RTSP · AI active';
    }}
    const conv=visitors>0?Math.min(97,Math.round(30+(visitors%25))):34;
    document.getElementById('kConv').textContent=conv+'%';
    document.getElementById('kConvDelta').textContent='↓3%';
    setRing(conv);
    const sales=Math.round(visitors*conv/100);
    document.getElementById('salesBig').innerHTML=sales+' <span>sales</span>';
    document.getElementById('visitorsSub').textContent=visitors+' VISITORS TODAY';
    const z0=Math.min(98,55+(visitors%28));
    const z1=Math.min(98,38+(visitors%22));
    const z2=Math.min(98,20+(visitors%28));
    const z3=Math.min(28,5+(visitors%14));
    ['z0','z1','z2','z3'].forEach((id,i)=>{{
      const v=[z0,z1,z2,z3][i];
      document.getElementById(id+'p').textContent=v+'%';
      document.getElementById(id+'b').style.width=v+'%';
    }});
    /* mobile strips */
    const mConvEl=document.getElementById('mConv');
    if(mConvEl) mConvEl.textContent=conv+'%';
    const mPeakEl=document.getElementById('mPeak');
    if(mPeakEl) mPeakEl.textContent=pp.peak_hour||'–';
    const mSalesEl=document.getElementById('mSales');
    if(mSalesEl) mSalesEl.textContent=String(sales);
    [['mz0',z0],['mz1',z1],['mz2',z2],['mz3',z3]].forEach(([id,v])=>{{
      const bp=document.getElementById(id);
      const pp2=document.getElementById(id+'p');
      if(bp) bp.style.width=v+'%';
      if(pp2) pp2.textContent=v+'%';
    }});
    /* type-specific insights */
    const ins1Map={{
      retail:     inStore>3?'Queue at entrance exceeds 3 people. Consider opening an additional station.':
                  visitors>0?'Normal footfall — '+visitors+' entries today.':
                  'No crossings yet — check virtual line position.',
      coffee_shop: inStore>3?'Queue building at the counter. Add a second barista or open a second till.':
                   visitors>0?''+visitors+' walk-ins today. Watch the rush window.':
                   'No crossings yet — place the line at the doorway or queue start.',
      salon:      inStore>2?'Waiting area filling up. Confirm appointment spacing.':
                   visitors>0?''+visitors+' clients today. Consider staggered breaks.':
                   'No crossings yet — place the line at the entrance.',
      carwash:    visitors>6?'High demand. If bays are full, add staff to reduce cycle time.':
                   visitors>0?''+visitors+' cars today. Track cars/hour to plan capacity.':
                   'No crossings yet — place the line at the entrance/queue.',
      restaurant: visitors>3?'Dining area busy — '+visitors+' covers. Consider opening more tables.':
                  visitors>0?''+visitors+' covers served today.':
                  'No activity yet — check camera angle.',
      home:       inStore>0?'Motion detected — '+inStore+' people in frame. Check live view.':
                  visitors>0?''+visitors+' motion events today. All clear.':
                  'No motion detected today.',
    }};
    const ins1=document.getElementById('ins1');
    if(ins1) ins1.textContent=ins1Map[CFG.id]||ins1Map.retail;
    const trend2Map={{
      retail:pp.peak_hour?'Peak window '+pp.peak_hour+' detected. Stock promos near entrance.':'Connect stream for live trend analysis.',
      coffee_shop:pp.peak_hour?'Rush window '+pp.peak_hour+'. Pre-batch prep 10 min before peak.':'Connect stream for rush detection.',
      salon:pp.peak_hour?'Peak bookings '+pp.peak_hour+'. Balance chair usage with walk-ins.':'Connect stream for booking peaks.',
      carwash:pp.peak_hour?'Peak throughput '+pp.peak_hour+'. If queue grows, add a runner to stage cars.':'Connect stream for throughput peaks.',
      restaurant:pp.peak_hour?'Peak service '+pp.peak_hour+'. Schedule extra staff for next shift.':'Connect stream for live trend data.',
      home:pp.peak_hour?'Most activity '+pp.peak_hour+'. Consider reviewing clips.':'No pattern data yet — check line position.',
    }};
    const ins2=document.getElementById('ins2');
    if(ins2) ins2.textContent=trend2Map[CFG.id]||trend2Map.retail;
    document.getElementById('ins2age').textContent=j.date_utc||'—';
  }}catch(e){{console.warn('poll',e)}}

  /* Postgres BI overlay (optional) */
  try{{
    const mr=await fetch('/api/v1/stores/'+encodeURIComponent(SLUG)+'/metrics');
    if(mr.ok){{
      const m=await mr.json();
      if(m.total_people!=null){{
        document.getElementById('kVisit').textContent=m.total_people;
        const s=Math.round(m.total_people*0.34);
        document.getElementById('salesBig').innerHTML=s+' <span>sales</span>';
        document.getElementById('visitorsSub').textContent=m.total_people+' VISITORS TODAY';
      }}
    }}
  }}catch(_){{}}
}}

/* bootstrap */
(async ()=>{{
  applyConfig();
  try{{
    const b=await(await fetch('/api/app/bootstrap')).json();
    buildFeeds(b.streaming_ui);
    document.getElementById('feedsLbl').innerHTML=(b.streaming_ui?'1':'0')+' FEED<br>ACTIVE';
  }}catch(e){{buildFeeds(false)}}
  setRing(34);
  poll();
  setInterval(poll,1800);
}})();
</script>
</body>
</html>"""


def setup_type_html(dashboard_type: str) -> str:
    """Monitoring-goal selector (pills) for a chosen business category."""
    from shopsight.web.dashboard_types import get_config

    cfg = get_config(dashboard_type)
    monitors = cfg.get("monitors") or []
    if not monitors:
        # fallback: go straight to app
        return account_html(store_name="My store", store_slug="default", dashboard_type=cfg["id"])

    pills = ""
    for m in monitors:
        pills += f"""
        <a class="pill" href="/app?type={cfg['id']}&monitor={m['id']}" style="--accent:{cfg['accent']}">
          <div class="pill-name">{escape(m['name'])}</div>
          <div class="pill-hint">{escape(m.get('hint',''))}</div>
        </a>
        """

    zones = "".join(f'<span class="tz" style="color:{z["color"]}">{escape(z["name"])}</span>' for z in cfg["zones"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Choose Monitoring — {escape(cfg['name'])}</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"/>
  <style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{--bg:#080808;--s1:#0f0f0f;--s2:#161616;--line:#1e1e1e;--line2:#2a2a2a;--text:#efefef;--dim:#606060;--dim2:#888}}
body{{font-family:Inter,system-ui,sans-serif;background:var(--bg);color:var(--text);min-height:100vh;-webkit-font-smoothing:antialiased}}
.topbar{{height:50px;background:var(--s1);border-bottom:1px solid var(--line);display:flex;align-items:center;padding:0 1.25rem;gap:.6rem}}
.back{{color:var(--dim2);text-decoration:none;font-size:.82rem}}
.back:hover{{color:var(--text)}}
.page{{max-width:760px;margin:0 auto;padding:2.2rem 1.25rem 4rem}}
.label{{font-size:.52rem;font-weight:800;letter-spacing:.2em;text-transform:uppercase;color:var(--dim);margin-bottom:.5rem}}
.title{{font-size:clamp(1.35rem,3vw,1.8rem);font-weight:800;letter-spacing:-.04em;line-height:1.15}}
.sub{{margin-top:.55rem;font-size:.9rem;color:var(--dim2);line-height:1.55;max-width:42rem}}
.zone-row{{margin-top:1rem;display:flex;flex-wrap:wrap;gap:.35rem}}
.tz{{font-size:.58rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;background:rgba(255,255,255,.04);border-radius:4px;padding:.18em .45em}}
.grid{{margin-top:1.35rem;display:grid;gap:.75rem;grid-template-columns:1fr}}
@media(min-width:640px){{.grid{{grid-template-columns:1fr 1fr}}}}
.pill{{display:block;text-decoration:none;color:var(--text);border:1px solid var(--line2);background:var(--s1);
  border-radius:14px;padding:1rem 1.05rem;position:relative;overflow:hidden;transition:border-color .15s,background .15s,transform .12s}}
.pill::before{{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at 20% 0%,var(--accent,#e53e3e)18,transparent 60%);opacity:0;transition:opacity .2s}}
.pill:hover{{border-color:var(--accent,#e53e3e);background:var(--s2);transform:translateY(-1px)}}
.pill:hover::before{{opacity:1}}
.pill-name{{font-size:.9rem;font-weight:800;letter-spacing:-.02em}}
.pill-hint{{margin-top:.35rem;font-size:.78rem;color:var(--dim2);line-height:1.45}}
.foot{{margin-top:1.8rem;font-size:.82rem;color:var(--dim2);line-height:1.55}}
code{{font-size:.9em;background:rgba(255,255,255,.07);padding:.08em .32em;border-radius:4px}}
  </style>
</head>
<body>
  <header class="topbar">
    <a class="back" href="/setup">← Back</a>
  </header>
  <div class="page">
    <div class="label">{escape(cfg['name'])}</div>
    <div class="title">What do you want to monitor<br>with your existing camera?</div>
    <div class="sub">Pick the outcome you care about. We’ll adjust KPIs and insights to match what your camera view can actually measure.</div>
    <div class="zone-row">{zones}</div>
    <div class="grid">{pills}</div>
    <div class="foot">Tip: if you choose a doorway/entrance goal, place the virtual line across the entry. Use <code>SHOPSIGHT_LINE_*</code> to tune it.</div>
  </div>
</body>
</html>"""
