"""Serialized publication of an explicitly validated combined Salve 1 stage.
Run from the canonical home worktree; all publishers on this PC must use it.
A direct Wrangler invocation or a different PC is NOT protected by this lock.
"""
import argparse,contextlib,hashlib,json,os,subprocess,sys,time
from pathlib import Path
from release_verify_current import fetch,load,digest,verify

MANIFESTS=('portal-release.json','release.json','games/release.json')
LOCK=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Salve1Release'/'production.lock'
@contextlib.contextmanager
def release_lock(path=LOCK):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('a+b') as f:
  f.seek(0,2)
  if not f.tell():f.write(b'0');f.flush()
  f.seek(0)
  try:
   if os.name=='nt':
    import msvcrt
    msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
   else:
    import fcntl
    fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  except OSError as e:raise RuntimeError('Another Salve 1 publisher holds the production lock. Rebuild from its live release before retrying.') from e
  try:yield
  finally:
   f.seek(0)
   if os.name=='nt':msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
   else:fcntl.flock(f.fileno(),fcntl.LOCK_UN)

def require(condition,message):
 if not condition:raise RuntimeError(message)
def files(stage):
 result={}
 for p in stage.rglob('*'):
  rel=p.relative_to(stage)
  if '.wrangler' in rel.parts:continue
  require(not p.is_symlink(),'Symlink in stage: '+str(rel))
  if p.is_file():result[rel.as_posix()]=digest(p.read_bytes())
 return result
def validate(stage):
 p=stage/'public';portal=load(p/MANIFESTS[0]);music=load(p/MANIFESTS[1]);games=load(p/MANIFESTS[2])
 for n in ('index.html','musicas/index.html','games/index.html','games/release.json','release.json','home/nav.css'):
  require(n in portal['files'],'Missing portal asset: '+n)
 for manifest,prefix,skip in ((portal,'',()),(music,'',('index.html','escolha.html','trilha.html')),(games,'games/',())):
  for n,h in manifest['files'].items():
   if n in skip:continue
   rel=Path(n);require(not rel.is_absolute() and '..' not in rel.parts and '\\' not in n,'Unsafe manifest path')
   require(digest((p/(prefix+n)).read_bytes())==h,'Manifest mismatch: '+prefix+n)
 return portal
def live_matches(baseline):
 for n in MANIFESTS:require(load(baseline/'public'/n)==json.loads(fetch('/'+n)),'Live changed: '+n+'; rebuild')
def check_delta(before,after,allowed):
 changed={n for n in set(before)|set(after) if before.get(n)!=after.get(n)}
 require(set(before)<=set(after),'Release removes existing files; requires separate reviewed migration')
 require(changed==set(allowed),'Unexpected delta: '+repr(sorted(changed^set(allowed))))
 return changed
def verify_after_deploy(stage,verify_fn=verify,match_fn=live_matches,sleep=time.sleep):
 # A just-published edge asset may not yet match; retry only while manifests
 # still identify the exact candidate. Never retry by deploying again.
 for attempt in range(3):
  try:verify_fn(stage/'public');return
  except (AssertionError,OSError) as exc:
   match_fn(stage)
   if attempt==2:raise
   print('Remote verification not yet consistent:',str(exc),'retry',attempt+1,flush=True)
   sleep(2*(attempt+1))
def main():
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--stage',required=True,type=Path);a.add_argument('--allow',action='append',default=[]);a.add_argument('--wrangler',type=Path);a.add_argument('--message',default='Salve 1 combined release');a.add_argument('--publish',action='store_true');args=a.parse_args()
 baseline=args.baseline.resolve();stage=args.stage.resolve();require(baseline!=stage,'Distinct stages required')
 with release_lock():
  old=validate(baseline);new=validate(stage);before=files(baseline);after=files(stage)
  changed=check_delta(before,after,args.allow);require(bool(changed),'No changes to publish')
  live_matches(baseline)
  print('LOCK ACQUIRED; exact live baseline',old['version'],'->',new['version'],flush=True)
  print('Approved changes:',*sorted(changed),sep='\n',flush=True)
  if not args.publish:
   print('CHECK ONLY: no deployment',flush=True);return
  require(args.wrangler and args.wrangler.is_file(),'Provide installed Wrangler JS CLI path')
  env=dict(os.environ,WRANGLER_SEND_METRICS='false')
  cmd=['node',str(args.wrangler.resolve()),'deploy']
  subprocess.run(cmd+['--dry-run'],cwd=stage,env=env,check=True)
  require(files(stage)==after,'Stage changed after validation')
  live_matches(baseline)
  subprocess.run(cmd+['--message',args.message],cwd=stage,env=env,check=True)
  # Never rollback blindly: another uncoordinated publisher may have deployed.
  verify_after_deploy(stage)
  print('PASS serialized publication and remote verification:',new['version'],flush=True)
if __name__=='__main__':main()
