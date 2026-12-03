import argparse,json,os,socket,subprocess,sys,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('suite',choices=['lab1','lab3','lab4','lab5','lab8']);p.add_argument('--collect',action='store_true');a=p.parse_args()
out=ROOT/'artifacts'/a.suite;out.mkdir(parents=True,exist_ok=True)
service=None;stream=None
try:
 if not a.collect and a.suite in ['lab5','lab8']:
  port=5050 if a.suite=='lab5' else 8010
  with socket.socket() as probe:probe.bind(('127.0.0.1',port))
  stream=(out/'service.log').open('wb')
  entry='app/api.py' if a.suite=='lab5' else 'server.py'
  service=subprocess.Popen([sys.executable,entry],cwd=ROOT/a.suite,stdout=stream,stderr=subprocess.STDOUT)
  url=f'http://127.0.0.1:{port}'+('/api/products' if a.suite=='lab5' else '/')
  for attempt in range(80):
   if service.poll() is not None:raise RuntimeError('service terminated; see service.log')
   try:
    with urllib.request.urlopen(url,timeout=.5) as r:
     if r.status==200:break
   except OSError:time.sleep(.2)
  else:raise RuntimeError('service readiness timeout')
 cmd=[sys.executable,'-m','pytest','-o','addopts=','-vv','tests/']
 if a.collect:cmd+=['--collect-only']
 else:cmd+=['--junitxml='+str(out/'junit.xml')]
 print('$ '+' '.join(cmd),flush=True)
 started=time.perf_counter();r=subprocess.run(cmd,cwd=ROOT/a.suite,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONIOENCODING='utf-8'))
 sys.stdout.buffer.write(r.stdout);sys.stdout.flush()
 (out/('collect.log' if a.collect else 'pytest.log')).write_bytes(r.stdout)
 result={'suite':a.suite,'exit_code':r.returncode,'elapsed_seconds':time.perf_counter()-started,'mode':'collection' if a.collect else 'execution'}
 (out/('collect.json' if a.collect else 'result.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result),flush=True);code=r.returncode
except Exception as e:
 print(type(e).__name__+': '+str(e),flush=True);code=2
finally:
 if service is not None:
  service.terminate()
  try:service.wait(timeout=8)
  except subprocess.TimeoutExpired:service.kill();service.wait()
 if stream:stream.close()
sys.exit(code)
