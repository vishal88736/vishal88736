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

svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="254" viewBox="0 0 1080 254">
<title>{sum(counts):,} public commits over eight weeks ending {end:%d %b %Y}</title>
<defs>
<linearGradient id="blue" x2="0" y2="1"><stop stop-color="#98bcff"/><stop offset="1" stop-color="#325fba"/></linearGradient>
</defs>
<rect width="1080" height="254" rx="16" fill="#090e19"/>
<g font-family="Arial,sans-serif" fill="#f2f5fb">
<text x="43" y="54" font-size="31" font-weight="bold">{sum(counts):,} public commits</text>
<text x="1037" y="53" font-size="22" fill="#adbed8" text-anchor="end">8 weeks ending {end:%d %b %Y}</text>
<path d="M42 197H1038" stroke="#28344a"/>
<g text-anchor="middle">''']
peak = max(1, max(counts))
for i, (day, n) in enumerate(zip(weeks, counts)):
    x = 106 + 124 * i
    height = max(2, round(93 * n / peak)) if n else 0
    svg.append(f'''<rect x="{x-32}" y="{197-height}" width="64" height="{height}" rx="3" fill="url(#blue)"/>
<text x="{x}" y="{185-height}" font-size="23">{n}</text>
<text x="{x}" y="231" fill="#adbed8" font-size="21">{day:%d %b}</text>''')
svg.append('</g></g></svg>')
Path('assets/commits.svg').write_text('\n'.join(svg) + '\n')
