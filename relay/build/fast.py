"""Build manifests concurrently. All group boundaries must match byte for byte.
The release runners still execute serially, starting with only the Blood file.
"""
from test import run, R, G, sha
from slotcodec import decode
from blocks import construct, order, java_table
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys, time, subprocess, tempfile, json
from pathlib import Path

from blocks import wrap, D

def checkpoints(group,table,keys):
 names=group.split()
 src=(R/'build/anchors'/ (names[-1]+'.in')).read_text()
 parts={}
 for k in reversed(names[:-1]):
  src=wrap[k](src)
  if k in keys:
   assert src.count(D)==1
   parts[k]=src.replace(D,java_table(table,k)).encode()
 assert set(parts)==set(keys)
 return parts

def build(full):
    names,seed=construct(full)
    table=seed.decode().split('r#"')[1].split('"#')[0]
    parts=table.split('X')
    groups=order(full)
    def start(i):
        first=groups[i][1].split()[0]
        return decode(i,parts[2*i])+java_table(table,first).encode()+decode(i,parts[2*i+1])
    if start(0)!=seed:raise ValueError("seed mismatch")
    # Four additional byte-for-byte comparisons subdivide the longest group.
    # Each subchain still consumes the previous guest's complete stdout.
    tasks={}
    for i,(_,group) in enumerate(groups):
        j=(i+1)%len(groups)
        seq=group.split()+(groups[j][0].split() if j else ['grass','brainfuck'])
        cuts=['priyoscript','lumapy','lithe','atlas'] if i==22 else []
        inner=checkpoints(group,table,cuts) if cuts else {}
        points=[0]+sorted(seq.index(k) for k in cuts)+[len(seq)]
        for h,(left,right) in enumerate(zip(points,points[1:])):
            tasks[i,h]=(seq[left:right],inner[seq[left]] if left else None,
                        inner[seq[right]] if right<len(seq) else None)
    def segment(key):
        i,h=key
        seq,initial,expected=tasks[key]
        data=start(i) if initial is None else initial
        log=[]
        for name in seq:
            t=time.monotonic()
            before=data
            try:data=run(name,data)
            except Exception as exc:raise RuntimeError((i,name,len(before))) from exc
            row=dict(id=name,size=len(before),sha256=sha(before),output_sha256=sha(data),**G[name])
            log.append((row,len(data),round(time.monotonic()-t,3)))
        if expected is None:expected=start((i+1)%len(groups))
        if data!=expected:raise ValueError((key,'boundary mismatch',sha(data),sha(expected)))
        return log
    print(len(names),'stages',len(seed),'seed bytes, build segments in parallel',flush=True)
    # Schedule the longest historical chains first. This affects build order only.
    priority=(22,10,18,6,7,4,13,5,8,20,21,14,9,12,3,19,11,17,15,16,2,1,0)
    keys=sorted(tasks,key=lambda k:priority.index(k[0]))
    with ThreadPoolExecutor(7) as workers:
        pending={workers.submit(segment,k):k for k in keys}
        def failed(task):
            if task.exception() is not None:
                import traceback
                traceback.print_exception(task.exception())
        for task in pending:
            task.add_done_callback(failed)
        results={}
        for job in as_completed(pending):
            key=pending[job]
            results[key]=job.result()
            i=key[0]
            if all(k in results for k in keys if k[0]==i):
                print('MATCH group',i,'to',(i+1)%len(groups),flush=True)
    result=[results[k] for k in sorted(tasks)]
    rows=[]
    for group in result:
        for row,size,elapsed in group:
            rows.append(row)
            print(len(rows),row['id'],row['size'],'->',size,elapsed)
    if names!=[r['id'] for r in rows] or len(set(names))!=len(rows) or len({r['sha256'] for r in rows})!=len(rows):
        raise ValueError('duplicate or incorrect sequence')
    for r,nextrow in zip(rows,rows[1:]+rows[:1]):
        if r['output_sha256']!=nextrow['sha256']:raise ValueError(r['id'])
    print('PASS',sha(seed))
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'input.blood'
        p.write_bytes(seed)
        stock=subprocess.run(['blood','run',str(p)],cwd=td,input=b'',capture_output=True,check=True,timeout=90).stdout
    if stock!=start(1):raise ValueError('stock compiler mismatch')
    print('PASS stock',sha(stock))
    (R/('seed.blood' if full else 'core.blood')).write_bytes(seed)
    (R/('manifest.json' if full else 'core.json')).write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':build('--templates' in sys.argv)
