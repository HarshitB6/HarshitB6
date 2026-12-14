"""Render a local weekly activity graph from GitHub contribution data."""
import json
from collections import defaultdict
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

root = Path(__file__).resolve().parent.parent
data = json.loads((root / "data/contributions.json").read_text(encoding="utf-8"))
weeks, dates = defaultdict(int), defaultdict(list)
for item in data["days"]:
    day = date.fromisoformat(item["date"])
    key = (day.isocalendar().year, day.isocalendar().week)
    weeks[key] += int(item["count"]); dates[key].append(item["date"])
keys = sorted(weeks); vals = [weeks[k] for k in keys]
w,h,left,right,top,bottom = 1120,310,70,28,78,55
pw,ph = w-left-right,h-top-bottom
maximum = max(5,((max(vals,default=0)+4)//5)*5)
pts = [(left+i*pw/max(1,len(keys)-1),top+ph*(1-v/maximum),v,k) for i,(k,v) in enumerate(zip(keys,vals))]
line = " ".join(f"{x:.1f},{y:.1f}" for x,y,_,_ in pts)
area = f"{left},{top+ph} {line} {pts[-1][0]:.1f},{top+ph}"
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">','<title id="title">GitHub activity graph for HarshitB6</title>','<desc id="desc">Weekly public contribution totals, refreshed hourly.</desc>',f'<rect width="{w}" height="{h}" rx="14" fill="#0b1118"/>',f'<text x="{left}" y="31" fill="#dce7f2" font-family="Arial,sans-serif" font-size="17" font-weight="700">Public GitHub activity</text>',f'<text x="{left}" y="54" fill="#8291a3" font-family="Arial,sans-serif" font-size="12">{len(vals)} weeks · {data["total_contributions"]} contributions · refreshed hourly</text>']
for t in range(5):
    y=top+ph*(1-t/4); n=round(maximum*t/4)
    out += [f'<line x1="{left}" y1="{y:.1f}" x2="{w-right}" y2="{y:.1f}" stroke="#202b38"/>',f'<text x="{left-12}" y="{y+4:.1f}" text-anchor="end" fill="#8291a3" font-family="Arial,sans-serif" font-size="10">{n}</text>']
out += [f'<polygon points="{area}" fill="#36c875" opacity=".12"/>',f'<polyline points="{line}" fill="none" stroke="#36c875" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>']
for i,(x,y,v,k) in enumerate(pts):
    if v:
        ds=dates[k]; title=escape(f"{ds[0]} — {ds[-1]}: {v} contributions")
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#36c875"><title>{title}</title></circle>')
    if i%max(1,len(pts)//14)==0 or i==len(pts)-1:
        month=date.fromisoformat(dates[k][0]).strftime("%b")
        out.append(f'<text x="{x:.1f}" y="{h-19}" text-anchor="middle" fill="#8291a3" font-family="Arial,sans-serif" font-size="10">{month}</text>')
out.append('</svg>')
(root / "activity-graph.svg").write_text("\n".join(out)+"\n",encoding="utf-8")
