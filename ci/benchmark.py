"""Compare actual suite execution on one runner; exclude dependency installation."""
import concurrent.futures,json,statistics,subprocess,sys,time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts'/'benchmark';OUT.mkdir(parents=True,exist_ok=True)
SUITES=['lab1','lab3','lab4','lab5']
def run(suite):
    r=subprocess.run([sys.executable,'ci/run_suite.py',suite],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    return suite,r.returncode,r.stdout
def measure(mode,round_no):
    start=time.perf_counter()
    if mode=='parallel':
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(run,SUITES))
    else:results=[run(suite) for suite in SUITES]
    seconds=time.perf_counter()-start
    for suite,code,output in results:
        (OUT/f'{round_no}-{mode}-{suite}.log').write_bytes(output)
    codes={suite:code for suite,code,_ in results}
    row={'round':round_no,'mode':mode,'seconds':seconds,'exit_codes':codes}
    print(json.dumps(row),flush=True)
    if any(codes.values()):raise RuntimeError('benchmark test failure: '+str(codes))
    return row
rows=[]
for round_no in range(1,4):
    modes=['sequential','parallel'] if round_no%2 else ['parallel','sequential']
    rows.extend(measure(mode,round_no) for mode in modes)
summary={'scope':'same runner; suite subprocess start through finish; dependencies and CI queue excluded',
         'suite_execution_items_per_mode':73,'rows':rows,
         'median_seconds':{mode:statistics.median(x['seconds'] for x in rows if x['mode']==mode) for mode in ['sequential','parallel']}}
(OUT/'timings.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary),flush=True)
