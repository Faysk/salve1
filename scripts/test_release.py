import argparse,pathlib,subprocess,sys,time,json
root=pathlib.Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--group',choices=['core','layout','features','accessibility','all'],default='all')
args=p.parse_args()
groups={
 'core':['release_check.py check','ranking_test.mjs','smoke.py'],
 'layout':['all_years.py','selected_years.py','era_visuals.py'],
 'features':['sharing_test.py','transfer_test.py','evidence_test.py','media_mode_test.py','preview_controls_test.py','year_story_test.py','round_motion_test.py','journey_test.py','compare_test.py','compact_flow_test.py','recording_review_test.py','launch_polish_test.py','track_evidence_test.py','rotation_test.py','expanded_transfer_test.py','pool_quality_test.py','social_share_test.py'],
 'accessibility':['accessibility.py','accessibility_expanded.py','keyboard_performance.py','transfer_full_test.py']
}
results=[]
for name,tests in groups.items():
    if args.group not in ('all',name):continue
    for test in tests:
        script,*params=test.split()
        cmd=['node' if script.endswith('.mjs') else sys.executable,str(root/'scripts'/script),*params]
        start=time.monotonic()
        result=subprocess.run(cmd,cwd=root,timeout=120,capture_output=True,encoding='utf-8',errors='replace')
        print(result.stdout,flush=True)
        results.append({'test':test,'exit':result.returncode,'seconds':round(time.monotonic()-start,1)})
        if result.returncode:
            print(result.stderr[-6000:],file=sys.stderr,flush=True)
            raise SystemExit(result.returncode)
print(json.dumps(results,indent=2),flush=True)
