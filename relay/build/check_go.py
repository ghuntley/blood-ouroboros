"""Scale the Go -> Aheui handoff with independently computed expected bytes."""
from test import R,run,sha,command
import subprocess,re,time
from blocks import D,construct,decode
d=construct(True)[1].decode().split('r#"')[1].split('"#')[0]
parts=d.split('X')
for size in (len(d),616447,1048576):
    table=('af25'*((size-len(d)+3)//4))[:size-len(d)]+d
    code=(R/'build/anchors/go.in').read_text().replace(D,table).encode()
    start=time.monotonic()
    p=subprocess.run(['/usr/bin/time','-l']+command('go'),input=code,capture_output=True,timeout=180,check=True)
    peak=int(re.search(rb'(\d+)  maximum resident set size',p.stderr)[1])
    elapsed=time.monotonic()-start
    expected=decode(9,parts[18])+table.encode()+decode(9,parts[19])
    output=run('aheui',p.stdout)
    if output!=expected:raise ValueError(size)
    print('PASS',size,len(p.stdout),len(output),sha(output),'Go seconds',round(elapsed,2),'Go RSS',peak,flush=True)
