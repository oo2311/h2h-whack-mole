import urllib.request,json,datetime,os
def fetch(ns):
 try:
  with urllib.request.urlopen(f'https://mantledb.sh/v2/export/{ns}',timeout=15) as r: return json.load(r).get('entries',{})
 except: return {}
players=sum(len([k for k in fetch(f'toktok-h2h-players-c8d21f-{i}') if '/u-' in k or k.startswith('u-')]) for i in range(128))
games=sum(len([k for k in fetch(f'toktok-h2h-games1-9e27b4-s{i}') if '/g-' in k or k.startswith('g-')]) for i in range(256))
visits=sum(v.get('count',0) for v in fetch('toktok-h2h-visits-7c41e9a2').values() if isinstance(v,dict))
path='stats/stats_daily.jsonl'; rows=[]
if os.path.exists(path):
 rows=[json.loads(l) for l in open(path).read().strip().splitlines() if l.strip()]
# Scheduled for 23:59 Asia/Shanghai, but GitHub may delay the run past
# midnight; a run before noon still belongs to the previous day.
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
today=(now-datetime.timedelta(days=1) if now.hour<12 else now).date().isoformat()
# Re-running for a date already recorded replaces that row instead of duplicating it.
if rows and rows[-1].get('date')==today: rows.pop()
prev=rows[-1] if rows else {'players_total':0,'games_total':0,'visits_total':0}
row={'date':today,'players_today':max(0,players-prev['players_total']),'games_today':max(0,games-prev['games_total']),'visits_today':max(0,visits-prev['visits_total']),'players_total':players,'games_total':games,'visits_total':visits}
rows.append(row)
open(path,'w').write('\n'.join(json.dumps(r,ensure_ascii=False) for r in rows)+'\n'); print(row)
