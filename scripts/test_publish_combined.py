"""Offline lock and release-delta tests, no production deployment."""
import subprocess,sys,tempfile
from pathlib import Path
from publish_combined import release_lock,check_delta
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
