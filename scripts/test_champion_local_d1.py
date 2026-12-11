"""Exercise the actual local Cloudflare Worker and local D1. Never use --remote."""
import argparse,json,os,pathlib,socket,subprocess,tempfile,time,urllib.request,urllib.error,uuid,shutil
p=argparse.ArgumentParser()
p.add_argument('--stage',type=pathlib.Path,required=True)
p.add_argument('--wrangler',type=pathlib.Path,required=True)
a=p.parse_args()
stage=a.stage.resolve()
cli=a.wrangler.resolve()
root=pathlib.Path(__file__).resolve().parents[1]
env=dict(os.environ,WRANGLER_SEND_METRICS='false')
with tempfile.TemporaryDirectory(prefix='salve1-champion-local-',ignore_cleanup_errors=True) as tmp:
 store=pathlib.Path(tmp)/'d1'
 def execute(sql):
  subprocess.run(['node',str(cli),'d1','execute','salve1-votes','--local','--persist-to',str(store),'--file',str(sql)],cwd=stage,env=env,check=True,stdout=subprocess.DEVNULL)
 execute(root/'schema.sql')
 execute(root/'migrations/0005_champion_votes.sql')
 execute(root/'migrations/0005_champion_votes.sql')
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 base=f'http://127.0.0.1:{port}'
 log=pathlib.Path(tmp)/'worker.log'
 with log.open('wb') as f:
  proc=subprocess.Popen(['node',str(cli),'dev','--local','--ip','127.0.0.1','--port',str(port),'--persist-to',str(store),'--compatibility-date','2026-10-30','--var','CHAMPION_RANKING_ENABLED:1'],cwd=stage,env=env,stdout=f,stderr=subprocess.STDOUT)
 try:
  def req(path,data=None,origin=None):
   headers={'User-Agent':'Salve1 local test'}
   if data is not None:headers.update({'Content-Type':'application/json','Origin':origin or base})
   r=urllib.request.Request(base+path,data=None if data is None else json.dumps(data).encode(),headers=headers)
   try:
    with urllib.request.urlopen(r,timeout=3) as resp:return resp.status,json.load(resp)
   except urllib.error.HTTPError as e:return e.code,json.load(e)
  deadline=time.monotonic()+22
  while True:
   if proc.poll() is not None:raise RuntimeError('Worker exited')
   try:
    status,initial=req('/api/champions/ranking?edition=music')
    if status==200:break
   except (OSError,ValueError):pass
   if time.monotonic()>deadline:raise RuntimeError('Worker did not become ready')
   time.sleep(.5)
  assert initial=={'edition':'music','rows':[]},initial
  cat=json.loads((stage/'public/catalog.json').read_bytes())
  pool=json.loads((stage/'public/pool.json').read_bytes())
  token=str(uuid.uuid4());other=str(uuid.uuid4())
  rank='/api/champions/ranking?edition=music';vote='/api/champions/vote?edition=music'
  first={'token':token,'year':1950,'id':cat['1950'][0][2]}
  second={'token':token,'year':1951,'id':pool['1951'][0][2]}
  assert req(vote,first,origin='https://invalid.example')[0]==403
  assert req(vote,{**first,'id':'00000000000'})[0]==400
  assert req(vote,first)==(200,{'ok':True})
  assert req(vote,second)==(200,{'ok':True})
  assert req(vote,{**second,'token':other})==(200,{'ok':True})
  assert req(rank)==(200,{'edition':'music','rows':[{'year':1951,'id':second['id'],'votes':2}]})
  assert req(vote,{'token':token,'remove':True})==(200,{'ok':True})
  assert req(rank)[1]['rows'][0]['votes']==1
  assert req(vote,{'token':other,'remove':True})==(200,{'ok':True})
  assert req(rank)[1]['rows']==[]
  for edition in ('games','anime','movies'):
   assert req('/api/champions/ranking?edition='+edition)[0]==503
  assert req('/api/ranking?year=1950')[1]['total']==0
  assert req('/api/games/ranking?year=2004')[0]==503
  print('PASS actual local Worker + D1: publish, replace, aggregate, remove, invalid origin/ID, preview gates, annual ranking isolation',flush=True)
 finally:
  if os.name=='nt':subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  else:proc.terminate()
  proc.wait(timeout=10)
  for attempt in range(10):
   try:shutil.rmtree(store);break
   except FileNotFoundError:break
   except PermissionError:time.sleep(.5)
  else:raise RuntimeError('Local database still locked after test shutdown')
  if log.exists():print(log.read_text(encoding='utf-8',errors='replace')[-1600:])