"""Warm editorial HTML + inline SVG report for Buhlmann-Straub Credibility Lab."""

from __future__ import annotations

from pathlib import Path

from .engine import BuhlmannStraubReport


def render_credibility_report_html(report: BuhlmannStraubReport, output_path: str | Path | None = None) -> str:
    """Render standalone warm SVG shrinkage chart comparing Raw vs. Credibility-Weighted Rates."""
    res = report.results
    w, h, pad_l, pad_r, pad_t, pad_b = 760, 270, 66, 28, 28, 56
    max_y = max(max(r.raw_pure_premium, r.credibility_premium) for r in res) * 1.15
    step = (w - pad_l - pad_r) / max(len(res), 1)
    mu_y = h - pad_b - (report.collective_mean_mu / max_y) * (h - pad_t - pad_b)

    bars = []
    for i, r in enumerate(res):
        x0 = pad_l + i * step + 14
        bw = max(14.0, (step - 34) / 2.0)
        h_raw = (r.raw_pure_premium / max_y) * (h - pad_t - pad_b)
        h_cred = (r.credibility_premium / max_y) * (h - pad_t - pad_b)
        bars.append(
            f'<rect x="{x0:.1f}" y="{h-pad_b-h_raw:.1f}" width="{bw:.1f}" height="{h_raw:.1f}" rx="4" fill="#fdba74"/>'
            f'<rect x="{x0+bw+4:.1f}" y="{h-pad_b-h_cred:.1f}" width="{bw:.1f}" height="{h_cred:.1f}" rx="4" fill="#c2410c"/>'
            f'<text x="{x0+bw+2:.1f}" y="{h-pad_b+18:.1f}" font-size="10" text-anchor="middle" fill="#6b4c3b">{r.group_id}</text>'
        )

    rows = "\n".join(
        f"<tr><td>{r.group_id}</td><td>{r.total_exposure:,.0f}</td><td>${r.raw_pure_premium:,.2f}</td>"
        f"<td>{r.credibility_z:.1%}</td><td><strong>${r.credibility_premium:,.2f}</strong></td>"
        f"<td>${r.shrinkage_delta:+,.2f}</td></tr>"
        for r in res
    )
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Buhlmann-Straub Credibility Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#2c1d13;margin:0;padding:32px}}
.wrap{{max-width:920px;margin:0 auto;background:#fffdf9;border:1px solid #efd8c2;border-radius:16px;padding:28px}}
h1{{margin:0 0 6px;color:#7c2d12}} .sub{{color:#6b4c3b;margin:0 0 20px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:20px}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px}}
.kpi .lbl{{font-size:12px;color:#9a3412;text-transform:uppercase}} .kpi .val{{font-size:19px;font-weight:700;margin-top:4px}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:18px}}
th,td{{padding:8px 10px;border-bottom:1px solid #f1dfce;text-align:right}} th:first-child,td:first-child{{text-align:left}}
th{{background:#fff4e6;color:#7c2d12}}
</style></head><body><div class="wrap">
<h1>Empirical Bayes Bühlmann-Straub Credibility Renewal Report</h1>
<p class="sub">Shrinks volatile small-fleet loss ratios toward the collective mean while preserving large-fleet experience.</p>
<div class="grid">
  <div class="kpi"><div class="lbl">Collective Mean (μ)</div><div class="val">${report.collective_mean_mu:,.2f}</div></div>
  <div class="kpi"><div class="lbl">Within-Group EPV (v)</div><div class="val">{report.epv_v_hat:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Between-Group VHM (a)</div><div class="val">{report.vhm_a_hat:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Bühlmann k = v/a</div><div class="val">{report.buhlmann_k:,.1f}</div></div>
</div>
<svg viewBox="0 0 {w} {h}" width="100%" style="background:#fffaf2;border:1px solid #f1dfce;border-radius:12px">
  {"".join(bars)}
  <line x1="{pad_l}" y1="{mu_y:.1f}" x2="{w-pad_r}" y2="{mu_y:.1f}" stroke="#15803d" stroke-width="2" stroke-dasharray="6,4"/>
  <text x="{pad_l+10}" y="{pad_t+12}" font-size="11" fill="#c2410c">■ Credibility Renewal Rate</text>
  <text x="{pad_l+180}" y="{pad_t+12}" font-size="11" fill="#d97706">■ Raw Historical Rate</text>
  <text x="{pad_l+340}" y="{pad_t+12}" font-size="11" fill="#15803d">-- Collective Mean μ (${report.collective_mean_mu:,.0f})</text>
</svg>
<table><thead><tr><th>Risk Group</th><th>Total Exposure</th><th>Raw Pure Prem</th><th>Credibility Z</th><th>Credibility Rate</th><th>Shrinkage</th></tr></thead>
<tbody>{rows}</tbody></table>
</div></body></html>
"""
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    return html
