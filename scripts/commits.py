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

svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="348" viewBox="0 0 1080 348">
<title>{sum(counts)} public commits in eight weeks ending {end:%d %b %Y}</title>
<defs><linearGradient id="mint" x2="0" y2="1"><stop stop-color="#72f3d0"/><stop offset="1" stop-color="#185849"/></linearGradient></defs>
<rect x="1" y="1" width="1078" height="346" rx="18" fill="#060708" stroke="#303638"/>
<g font-family="Arial,sans-serif" fill="#fafafa">
<text x="48" y="62" font-size="37" font-weight="bold">{sum(counts):,} public commits</text>
<text x="1030" y="60" font-size="23" text-anchor="end" fill="#72f3d0">8 weeks ending {end:%d %b %Y} ↗</text>
<path d="M48 284H1032M48 211H1032M48 138H1032" stroke="#25292c"/>
<g text-anchor="middle">''']
for i, (day, n) in enumerate(zip(weeks, counts)):
    x = 109 + 123*i
    h = round(146*n/max(1, max(counts)))
    svg.append(f'''<rect x="{x-38}" y="{284-h}" width="76" height="{h}" rx="5" fill="url(#mint)"/>
<text x="{x}" y="{270-h}" font-size="26" font-weight="bold">{n}</text>
<text x="{x}" y="321" fill="#c0c9ce" font-size="22">{day:%d %b}</text>''')
svg.append('</g></g></svg>')
Path('assets/commits.svg').write_text('\n'.join(svg) + '\n')
