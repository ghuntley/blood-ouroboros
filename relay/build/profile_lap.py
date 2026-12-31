"""An extra serialized macOS lap with per-command time and RSS observations."""
import csv,subprocess,time,re,json
import test
from test import R,sha
rows=json.loads((R/'manifest.json').read_text())
def measure(cmd,b):
 p=subprocess.run(['/usr/bin/time','-l']+cmd,input=b,capture_output=True,timeout=240)
 if p.returncode:raise ValueError((cmd,p.returncode,p.stderr[:200]))
 m=re.findall(rb'(\d+)\s+maximum resident set size',p.stderr)
 if not m:raise ValueError('RSS unavailable')
 peaks.append(int(m[-1]))
 return p.stdout
test.call=measure
data=(R/'seed.blood').read_bytes()
with (R/'proof/profile.csv').open('w') as f:
 w=csv.writer(f)
 w.writerow(['step','id','input_bytes','output_bytes','seconds','max_command_rss_bytes','output_sha256'])
 for i,row in enumerate(rows,1):
  k=row['id'];peaks=[]
  assert len(data)==row['size'] and sha(data)==row['sha256']
  start=time.monotonic()
  data=test.run(k,data)
  elapsed=time.monotonic()-start
  if sha(data)!=row['output_sha256']:raise ValueError(k)
  w.writerow([i,k,row['size'],len(data),round(elapsed,4),max(peaks),sha(data)])
  f.flush()
if data!=(R/'seed.blood').read_bytes():raise ValueError('return')
print('PASS',len(rows),sha(data))
