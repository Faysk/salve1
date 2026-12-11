"""Offline lock and release-delta tests, no production deployment."""
import subprocess,sys,tempfile
from pathlib import Path
from publish_combined import release_lock,check_delta,verify_after_deploy
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'production.lock'
 child="from publish_combined import release_lock;from pathlib import Path;import sys;\nwith release_lock(Path(sys.argv[1])):print('acquired')"
 with release_lock(p):
  r=subprocess.run([sys.executable,'-c',child,str(p)],cwd=Path(__file__).parent,capture_output=True,text=True)
  assert r.returncode!=0 and 'Another Salve 1 publisher' in r.stderr
 r=subprocess.run([sys.executable,'-c',child,str(p)],cwd=Path(__file__).parent,capture_output=True,text=True)
 assert r.returncode==0 and 'acquired' in r.stdout
assert check_delta({'a':'1'},{'a':'2','b':'3'},['a','b'])=={'a','b'}
for before,after,allowed in [({'a':'1'},{},['a']),({'a':'1'},{'a':'2'},[]),({'a':'1'},{'a':'1'},['a'])]:
 try:check_delta(before,after,allowed)
 except RuntimeError:pass
 else:raise AssertionError('unsafe delta accepted')
print('PASS cross-process lock, release after exit, allowed delta, rejection of removal and undeclared edits')

calls=[]
def transient(p):
 calls.append('verify')
 if calls.count('verify')==1:raise AssertionError('/home/home.css')
verify_after_deploy(Path('stage'),transient,lambda p:calls.append('match'),lambda n:calls.append('sleep'))
assert calls==['verify','match','sleep','verify']
def fail(p):raise AssertionError('hash')
def stale(p):raise RuntimeError('Live changed')
try:verify_after_deploy(Path('stage'),fail,stale,lambda n:None)
except RuntimeError:pass
else:raise AssertionError('stale release retried')
try:verify_after_deploy(Path('stage'),fail,lambda p:None,lambda n:None)
except AssertionError:pass
else:raise AssertionError('persistent hash failure ignored')
print('PASS bounded post-deploy verification, no retry after manifest change')
