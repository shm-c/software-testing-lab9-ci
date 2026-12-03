import json,os,subprocess,sys,time
from pathlib import Path
start=time.perf_counter()
r=subprocess.run([sys.executable,'-m','pip','install','-r','ci/requirements.lock'])
result={'stage':'dependency-install','seconds':time.perf_counter()-start,'cache_hit':os.getenv('CACHE_HIT','unknown'),'exit_code':r.returncode}
Path('artifacts').mkdir(exist_ok=True);Path('artifacts/install.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result),flush=True)
if os.getenv('GITHUB_STEP_SUMMARY'):
 with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write('Dependency install: '+json.dumps(result)+'\n')
sys.exit(r.returncode)
