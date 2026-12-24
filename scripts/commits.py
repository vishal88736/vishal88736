"""Draw the last eight complete Monday-Sunday weeks from public commit search."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import subprocess

today = datetime.now(timezone.utc).date()
week = timedelta(days=7)
start = today - timedelta(days=today.weekday()) - 8 * week
weeks = [start + i * week for i in range(8)]
counts = []
for day in weeks:
    end = day + timedelta(days=6)
    query = f'author:vishal88736 is:public author-date:{day}..{end}'
    result = json.loads(subprocess.check_output([
        'gh', 'api', '-X', 'GET', 'search/commits', '-f', f'q={query}', '-f', 'per_page=1'
    ]))
    if result['incomplete_results']:
        raise RuntimeError(f'Incomplete search for {day}')
    counts.append(result['total_count'])
    print(day, end, counts[-1], flush=True)

points = [(358 + 94*i, 208 - round(130*n/max(1,max(counts)))) for i,n in enumerate(counts)]
line = ' '.join(f'{x},{y}' for x,y in points)
svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="282" viewBox="0 0 1080 282">
<title>{sum(counts)} public commits over eight weeks ending {end:%d %b %Y}</title>
<defs><linearGradient id="area" x2="0" y2="1"><stop stop-color="#e03850" stop-opacity=".52"/><stop offset="1" stop-color="#e03850" stop-opacity=".03"/></linearGradient></defs>
<rect width="1080" height="282" fill="#091930"/>
<path d="M0 0h297v282H0Z" fill="#11294a"/>
<path d="M0 0H297M0 282H297" stroke="#c82341" stroke-width="18"/>
<g font-family="Arial,sans-serif" text-anchor="middle" fill="#fff1d8">
<text x="148" y="59" font-weight="bold" font-size="21" letter-spacing="2">PUBLIC COMMITS</text>
<text x="148" y="154" font-size="{min(92,350//len(f'{sum(counts):,}'))}" font-weight="900">{sum(counts):,}</text>
<text x="148" y="202" font-size="22" fill="#c1d5ee">8 weeks ending</text>
<text x="148" y="232" font-size="23" font-weight="bold">{end:%d %b %Y}</text>
<path d="M339 78H1035M339 143H1035M339 208H1035" stroke="#345071" stroke-dasharray="5 5"/>
<polygon points="358,215 {line} 1016,215" fill="url(#area)"/>
<polyline points="{line}" fill="none" stroke="#ff5264" stroke-linejoin="round" stroke-width="5"/>''']
for day,n,(x,y) in zip(weeks, counts, points):
    svg.append(f'''<circle cx="{x}" cy="{y}" r="8" fill="#fff1d8" stroke="#ba1b39" stroke-width="4"/>
<text x="{x}" y="{y-21}" font-size="25" font-weight="bold">{n}</text>
<text x="{x}" y="252" fill="#c1d5ee" font-size="21">{day:%d %b}</text>''')
svg.append('</g></svg>')
Path('assets/commits.svg').write_text('\n'.join(svg) + '\n')
