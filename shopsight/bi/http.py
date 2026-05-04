"""FastAPI BI routes (/api/v1) + minimal Insights dashboard HTML."""

from __future__ import annotations

import logging
import os
from datetime import timezone
from typing import Callable, Dict, Iterator, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from shopsight.bi.repo import aggregate_store_day, get_daily_metric_row, store_id_for_slug

logger = logging.getLogger(__name__)


def optional_session_factory(database_url: str):
    """Return sqlalchemy sessionmaker or None if URL missing or DB unreachable."""
    if not database_url.strip():
        return None
    import shopsight.bi.models  # noqa: F401
    from shopsight.bi.session import init_tables

    try:
        return init_tables(database_url.strip())
    except Exception as e:
        logger.warning("PostgreSQL BI init failed (server continues without BI): %s", e)
        return None
    """FastAPI dependency factory."""

    def dep() -> Iterator[Session]:
        s = session_factory()
        try:
            yield s
        finally:
            s.close()

    return Depends(dep)


def build_bi_router(session_factory):
    gd = _session_dep(session_factory)
    r = APIRouter(prefix="/api/v1")

    @r.get("/stores")
    def list_stores(session: Session = gd) -> Dict:
        from sqlalchemy import select

        from shopsight.bi.models import Store

        rows = session.execute(select(Store)).scalars().all()
        return {
            "stores": [
                {"id": str(s.id), "name": s.name, "slug": s.slug} for s in rows
            ]
        }

    @r.get("/stores/{slug}/metrics")
    def metrics(slug: str, session: Session = gd, date: Optional[str] = Query(None)):
        from datetime import datetime

        day = (
            datetime.now(timezone.utc).strftime("%Y-%m-%d")
            if not date or not date.strip()
            else date.strip()
        )

        sid = store_id_for_slug(session, slug)
        if sid is None:
            raise HTTPException(status_code=404, detail=f"unknown store `{slug}`")
        agg = aggregate_store_day(session, sid, day)
        rollup = get_daily_metric_row(session, sid, day)
        return {
            "store_slug": slug,
            **agg,
            "rollup": (
                None
                if rollup is None
                else {
                    "total_entries": rollup.total_entries,
                    "total_exits": rollup.total_exits,
                    "peak_hour_label_cache": rollup.peak_hour_label,
                }
            ),
        }

    @r.get("/stores/{slug}/daily-summary")
    def daily(slug: str, session: Session = gd, date: Optional[str] = Query(None)):
        """Spec alias name — same payload as `/metrics`."""
        return metrics(slug=slug, session=session, date=date)

    return r


def insights_bundle_html() -> str:
    slug = os.environ.get("SHOPSIGHT_STORE_SLUG", "default").strip() or "default"
    return INSIGHT_HTML.format(slug=slug)


INSIGHT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1"/>
  <title>ShopSight — Insights</title>
  <style>
:root {{ --bg:#050508; --panel:#12121a; --muted:#6b7380; --text:#eef1f8; --line:#272a39; }}
html,body {{ margin:0; background:var(--bg); color:var(--text);
  font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; }}
header {{ padding:1.65rem clamp(1.2rem,3vw,2.25rem); border-bottom:1px solid var(--line); }}
.logo {{ letter-spacing:.2em;font-size:.7rem;color:var(--muted);text-transform:uppercase; }}
h1 {{ margin:.36rem 0;font-size:clamp(1.4rem,2.8vw,1.92rem);font-weight:690;letter-spacing:-.03em;}}
p.lead {{ color:var(--muted);margin:.52rem 0 0;line-height:1.52;max-width:44rem;font-size:.95rem;}}
main {{ padding:1.65rem clamp(1.2rem,3vw,2rem);max-width:900px;margin:0 auto;}}
.cards {{ display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));}}
.card {{ padding:18px;border-radius:16px;background:linear-gradient(135deg,var(--panel),#0c0c13);
  border:1px solid #1d2230;}}
.card .lbl {{ font-size:.64rem;color:var(--muted);letter-spacing:.11em;text-transform:uppercase;}}
.card .n {{ margin-top:.45rem;font-size:1.9rem;font-weight:720;letter-spacing:-.04em;color:#eaf0ff;}}
.card .hint {{ margin-top:.45rem;color:#8490a9;font-size:.78rem;line-height:1.42; }}
.story {{ margin-top:28px;line-height:1.55;color:#bfc6d9;font-size:.96rem;font-weight:395;letter-spacing:.01em;}}
.err {{margin-top:22px;color:#fca5a5;font-size:.9rem;}}</style></head><body><header><div class="logo">visibility</div>
<h1>Today&apos;s doorway moment.</h1>
<p class="lead">Rolling counts from Postgres for store slug <code>{slug}</code>. Wired for small retail BI — fewer charts, sharper signal.</p>
</header><main><div id="e" class="err" hidden></div><section class="cards" id="cards"></section>
<p id="story" class="story" style="opacity:0;"></p></main>
<script>
const SLUG="{slug}";
async function poll() {{
  const el=document.getElementById('e'); const cards=document.getElementById('cards');
  const r = await fetch('/api/v1/stores/'+encodeURIComponent(SLUG)+'/metrics');
  if (!r.ok) {{ el.hidden=false; el.textContent='PostgreSQL BI unavailable ('+ r.status +
    '). Set SHOPSIGHT_DATABASE_URL + run ingestion (python -m shopsight.main); tables are created automatically.'); cards.innerHTML='';return; }}
  el.hidden=true;
  const j = await r.json();

  const dt = j.date || '';
  cards.innerHTML =
    '<div class="card"><div class="lbl">Visitors</div><div class="n">' + (j.total_people||0) +
    '</div><div class="hint">entries — ' + dt + ' UTC</div></div>' +
    '<div class="card"><div class="lbl">Peak</div><div class="n">' + (j.peak_hour || '–') +
    '</div><div class="hint">busiest hour-long window</div></div>' +
    '<div class="card"><div class="lbl">Dwell avg</div><div class="n">' +
    (j.average_dwell_time_sec != null ? j.average_dwell_time_sec : '–') +
    '</div><div class="hint">seconds</div></div>';

  const s = (j.total_people||0) + ' people entered today (UTC ' + dt + ').' +
      (j.peak_hour ? (' Busiest ' + j.peak_hour + '.') : '');
  const st=document.getElementById('story'); st.textContent=s; st.style.opacity='1';
}}
setInterval(poll, 4600); poll();
</script></body></html>"""
