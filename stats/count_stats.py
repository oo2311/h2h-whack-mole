import urllib.request,json,datetime,os
def fetch(ns):
 try:
  with urllib.request.urlopen(f'https://mantledb.sh/v2/export/{ns}',timeout=15) as r: return json.load(r).get('entries',{})
 except: return {}
players=sum(len([k for k in fetch(f'toktok-h2h-players-c8d21f-{i}') if '/u-' in k or k.startswith('u-')]) for i in range(128))
games=sum(len([k for k in fetch(f'toktok-h2h-games1-9e27b4-s{i}') if '/g-' in k or k.startswith('g-')]) for i in range(256))
visits=sum(v.get('count',0) for v in fetch('toktok-h2h-visits-7c41e9a2').values() if isinstance(v,dict))
path='stats/stats_daily.jsonl'; prev={'players_total':0,'games_total':0,'visits_total':0}
if os.path.exists(path):
 lines=open(path).read().strip().splitlines()
 if lines: prev=json.loads(lines[-1])
today=(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))-datetime.timedelta(minutes=5)).date().isoformat()
row={'date':today,'players_today':max(0,players-prev['players_total']),'games_today':max(0,games-prev['games_total']),'visits_today':max(0,visits-prev['visits_total']),'players_total':players,'games_total':games,'visits_total':visits}
open(path,'a').write(json.dumps(row,ensure_ascii=False)+'\n'); print(row)
