"""Reconstruct a disposable exact-live stage from hash-verified existing assets."""
import argparse,json,shutil
from pathlib import Path
from publish_combined import validate,live_matches
from verify_multicategory import digest,load
p=argparse.ArgumentParser()
p.add_argument('--base',required=True,type=Path)
p.add_argument('--assets',required=True,type=Path)
p.add_argument('--out',required=True,type=Path)
a=p.parse_args()
base,assets,out=(x.resolve() for x in (a.base,a.assets,a.out))
assert base.is_dir() and assets.is_dir() and not out.exists()
live_matches(base)
shutil.copytree(base,out,ignore=shutil.ignore_patterns('.wrangler'))
public=out/'public'
manifests=[('portal-release.json','',()),('release.json','',('index.html','escolha.html','trilha.html')),('games/release.json','games/',())]
expected={}
for name,prefix,skip in manifests:
 for n,h in load(public/name)['files'].items():
  if n in skip:continue
  path=prefix+n
  assert not Path(path).is_absolute() and '..' not in Path(path).parts
  assert path not in expected or expected[path]==h,path
  expected[path]=h
repaired=[]
for n,h in expected.items():
 target=public/n
 if target.is_file() and digest(target.read_bytes())==h:continue
 source=assets/'public'/n
 assert source.is_file() and digest(source.read_bytes())==h,n
 target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(source,target);repaired.append(n)
validate(out);live_matches(out)
print('PASS exact-live stage restored:',repaired,flush=True)