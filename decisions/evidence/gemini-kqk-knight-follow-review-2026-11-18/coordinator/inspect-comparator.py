from pathlib import Path
s=Path('/home/danie/independent-reviews/gemini-2026-11-18-kqk-knight-follow/work/comparison.py').read_text().splitlines()
for a,b in [(270,375),(514,555),(575,700),(721,733),(837,878)]:
 print('\n'.join(s[a-1:b]))
