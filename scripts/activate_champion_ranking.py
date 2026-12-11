"""Activate the opt-in music champion ranking on an exact, validated live baseline."""
import argparse,json,os,subprocess
from pathlib import Path
from publish_combined import release_lock,validate,files,check_delta,live_matches,verify_after_deploy
from verify_multicategory import fetch,load,digest,write
ROOT=Path(__file__).resolve().parents[1]
ALLOW={'public/portal-release.json','public/battle/app.mjs','public/battle/battle.css','public/battle/index.html','public/battle/ranking.mjs','public/battle/privacy.html','worker.js','champion-ranking.mjs','wrangler.json'}
def schema_ok(rows):
 return [(r['name'],r['type'],r['notnull'],r['pk']) for r in rows]==[('edition','TEXT',1,1),('voter','TEXT',1,2),('year','INTEGER',1,0),('candidate','TEXT',1,0)]
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--baseline',type=Path,required=True)
 p.add_argument('--stage',type=Path,required=True)
 p.add_argument('--wrangler',type=Path,required=True)
 p.add_argument('--publish',action='store_true')
 a=p.parse_args()
 baseline,stage,cli=(v.resolve() for v in (a.baseline,a.stage,a.wrangler))
 assert baseline!=stage and cli.is_file()
 with release_lock():
  old=validate(baseline)
  live_matches(baseline)
  cfg=load(stage/'wrangler.json')
  oldcfg=load(baseline/'wrangler.json')
  assert cfg['d1_databases']==oldcfg['d1_databases']
  assert cfg['d1_databases'][0]['database_name']=='salve1-votes'
  assert cfg['d1_databases'][0]['database_id']=='9a9c9380-fc9a-49ec-b2ea-91dbb3602cb8'
  assert cfg['vars']['CHAMPION_RANKING_ENABLED'] in ('0','1')
  cfg['vars']['CHAMPION_RANKING_ENABLED']='1'
  write(stage/'wrangler.json',cfg)
  m=load(stage/'public/portal-release.json')
  m['version']=old['version']+'-champions'
  m['champion_ranking']='music'
  write(stage/'public/portal-release.json',m)
  validate(stage)
  before,after=files(baseline),files(stage)
  check_delta(before,after,ALLOW)
  env=dict(os.environ,WRANGLER_SEND_METRICS='false')
  cmd=['node',str(cli)]
  def db(query=None,path=None):
   args=cmd+['d1','execute','salve1-votes','--remote','--json']
   args+=['--command',query] if query else ['--file',str(path),'--yes']
   if path is not None:
    subprocess.run(args,cwd=stage,env=env,check=True)
    return None # Wrangler file mode is not consistently JSON; verify schema afterwards.
   result=json.loads(subprocess.check_output(args,cwd=stage,env=env,encoding='utf-8'))
   assert all(r['success'] for r in result),result
   return result
  migration=ROOT/'migrations/0005_champion_votes.sql'
  statements=[x.strip() for x in migration.read_text(encoding='utf-8').split(';') if x.strip()]
  assert len(statements)==2 and 'CREATE TABLE IF NOT EXISTS champion_votes (' in statements[0] and statements[1]=='CREATE INDEX IF NOT EXISTS champion_votes_edition_candidate ON champion_votes(edition,year,candidate)'
  assert not any(word in migration.read_text().upper() for word in ('DROP ','ALTER ','DELETE ','UPDATE ','INSERT '))
  subprocess.run(cmd+['deploy','--dry-run'],cwd=stage,env=env,check=True)
  assert files(stage)==after,'Stage changed after dry run'
  live_matches(baseline)
  existing=db("SELECT name,type FROM sqlite_master WHERE name IN ('votes','champion_votes','champion_votes_edition_candidate')")[0]['results']
  names={r['name'] for r in existing}
  assert 'votes' in names
  if 'champion_votes' in names:
   assert schema_ok(db('PRAGMA table_info(champion_votes)')[0]['results']),'Unexpected champion schema'
   assert 'champion_votes_edition_candidate' in names,'Missing champion index; review'
  else:assert 'champion_votes_edition_candidate' not in names
  print('PASS activation preflight; exact baseline and isolated migration',flush=True)
  if not a.publish:
   print('CHECK ONLY; no production writes or deploy',flush=True);return
  # Only create the new isolated table and index, never mutate yearly votes.
  live_matches(baseline)
  if 'champion_votes' not in names:
   db(path=migration)
  assert schema_ok(db('PRAGMA table_info(champion_votes)')[0]['results'])
  assert db("SELECT name FROM sqlite_master WHERE type='index' AND name='champion_votes_edition_candidate'")[0]['results']
  live_matches(baseline)
  subprocess.run(cmd+['deploy','--message','Salve 1 music champion ranking'],cwd=stage,env=env,check=True)
  verify_after_deploy(stage)
  data=json.loads(fetch('/api/champions/ranking?edition=music'))
  assert data['edition']=='music' and isinstance(data['rows'],list)
  import urllib.error
  for e in ('games','anime','movies'):
   try:fetch('/api/champions/ranking?edition='+e);raise AssertionError(e)
   except urllib.error.HTTPError as ex:assert ex.code==503,e
  print('PASS production champion GET, preview gates, existing rankings and exact manifests; no test votes written',flush=True)
if __name__=='__main__':main()