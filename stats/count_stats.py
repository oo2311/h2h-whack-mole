import concurrent.futures,datetime,json,os,sys,time,urllib.request
# MantleDB rejects requests without a browser-like User-Agent (HTTP 403).
# Always send one, retry, and never silently count a failed read as 0:
# that is how a whole day got recorded as all zeros.
UA={'User-Agent':'Mozilla/5.0'}
def fetch(ns,tries=3):
 for i in range(tries):
  req=urllib.request.Request(f'https://mantledb.sh/v2/export/{ns}',headers=UA)
  try:
   with urllib.request.urlopen(req,timeout=20) as r: return json.load(r).get('entries',{})
  except Exception as e:
   print(f'fetch {ns} try {i+1} failed: {e}',file=sys.stderr); time.sleep(0.6*(i+1))
 return None
def count_keys(namespaces,marker):
 total=failed=0
 with concurrent.futures.ThreadPoolExecutor(16) as ex:
  for entries in ex.map(fetch,namespaces):
   if entries is None: failed+=1
   else: total+=len([k for k in entries if marker in k or k.startswith(marker[1:])])
 return total,failed
def main():
 players,pf=count_keys([f'toktok-h2h-players-c8d21f-{i}' for i in range(128)],'/u-')
 games,gf=count_keys([f'toktok-h2h-games1-9e27b4-s{i}' for i in range(256)],'/g-')
 ventries=fetch('toktok-h2h-visits-7c41e9a2')
 vf=0 if ventries is not None else 1
 visits=sum(v.get('count',0) for v in (ventries or {}).values() if isinstance(v,dict))
 failed=pf+gf+vf
 print(f'players={players} games={games} visits={visits} failed_shards={failed}')
 path='stats/stats_daily.jsonl'; rows=[]
 if os.path.exists(path):
  rows=[json.loads(l) for l in open(path).read().strip().splitlines() if l.strip()]
 # Scheduled 23:59 Asia/Shanghai; GitHub may delay past midnight, so a
 # run before noon still belongs to the previous day.
 now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
 today=(now-datetime.timedelta(days=1) if now.hour<12 else now).date().isoformat()
 # Re-running a recorded date replaces that row instead of duplicating it.
 if rows and rows[-1].get('date')==today: rows.pop()
 prev=rows[-1] if rows else {'players_total':0,'games_total':0,'visits_total':0}
 # Backfilled rows may have visits_total null: visits have no per-visit
 # timestamps, so they cannot be split by day for those early rows.
 prev_visits=prev.get('visits_total')
 # Refuse snapshots built on failed reads: fail loudly, never write 0s.
 if failed>38 or (failed and (players<prev['players_total'] or games<prev['games_total'] or (prev_visits is not None and visits<prev_visits))):
  print(f'ERROR: {failed} shard reads failed, snapshot not written',file=sys.stderr); sys.exit(1)
 row={'date':today,'players_today':max(0,players-prev['players_total']),'games_today':max(0,games-prev['games_total']),'visits_today':None if prev_visits is None else max(0,visits-prev_visits),'players_total':players,'games_total':games,'visits_total':visits,'failed_shards':failed}
 rows.append(row)
 open(path,'w').write('\n'.join(json.dumps(r,ensure_ascii=False) for r in rows)+'\n'); print(row)
if __name__=='__main__': main()
