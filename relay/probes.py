"""Validate a newly merged group and all changed handoffs."""
from pathlib import Path as P
from blocks import order,wrap,D,java_table,rustlangs
from test import run,G,sha,test,R
from slotcodec import encode,decode
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import sys
j=int(sys.argv[1])
batch=P('../../spr520')
prev=set((batch/('ids'+str(j-1))).read_text().split())
new=set(G)-prev
assert prev<=set(G) and new
assert len({g['ref'].casefold() for g in G.values()})==len(G)
assert len({(v['vm'],tuple(v['args'])) for k,v in G.items() if k not in ('c','cpp')})==len(G)-2
for k in new:
 assert len(G[k]['tests'])>=2 and all(len(set(s))>=2 for s in zip(*G[k]['tests'])),k
import csv,collections,sqlite3,json
labels={"__file__":str(R/"build/roster.py")}
exec((R/'build/roster.py').read_text().split('assert set(labels)')[0],labels)
byname=collections.defaultdict(list)
for k,v in labels['labels'].items():byname[v[0].casefold()].append(k)
with sqlite3.connect('file:'+str(R.parents[1]/'worldcount/queue.sqlite')+'?mode=ro',uri=True) as db:
 ready={x[0] for x in db.execute('select name from ready')}
admit_clean_reviews=set()
for _aj in P('/Users/ghuntley/.gemini/antigravity/scratch/teamwork/683a4c74-ef9f-43c8-b3d4-ee515220c02d/.agents/teamwork/messages').glob('m4_*_dedup_audit.json'):
 for _s in json.loads(_aj.read_text()).get('admit_clean_stages',[]):admit_clean_reviews.add((_s['id'],_s['name']))
for k in new:
 n=labels['labels'][k][0]
 assert len(byname[n.casefold()])==1 and (n in ready or (k,n) in admit_clean_reviews),(k,n,byname[n.casefold()])
full=order(True); seen=set()
names=[n for pre,grp in full for n in (pre+" "+grp).split()]+["grass","brainfuck"]
assert len(names)==len(set(names))==len(G) and set(names)==set(G),[k for k in set(names) if names.count(k)>1]
from guard import check
check(order)
core=order(False)
core_ids=[k for prefix,group in core for k in (prefix+' '+group).split()]+['grass','brainfuck']
assert len(core_ids)==len(names)-10 and [k for k in names if k in set(core_ids)]==core_ids
def windows(routes):
 forced=set(sys.argv[2:])
 for i,(_,group) in sorted(enumerate(routes),key=lambda t:(t[0] not in (9,14,18,11,21),t[0])):
  if routes is core and group==full[i][1]:continue
  *w,a=group.split()
  if not new.intersection(w) and not forced.intersection(w):continue
  names=w+[a];ids={h for k,n in enumerate(w) if n in new for h in (k,k-1) if h>=0}
  ids.update(u for u,x in enumerate(w) if x in forced)
  s=(R/'build/anchors'/(a+'.in')).read_text()
  for k in reversed(range(len(w))):
   n=w[k];before=wrap[n](s)
   assert len(before)<=145000000,(i,n,len(before))
   if k in ids:
    seen.add(n)
    yield n,names[k+1],before,s
   s=before
  for side in s.split(D):
   if i in [6,7] or i>=23:assert decode(i,encode(i,side.encode()))==side.encode()
   if i in (8,10,14,15,16,17,18,19,21):assert side.isascii()
  assert s.count(D)==1 and len(s)<=16000000,(i,len(s))
  print(i,len(s),sorted(set(w)&new),flush=True,file=sys.stderr)
def probe(row):
 (n,nxt,s,t),size=row
 d=(('0123456789abcdef'*256+'X')*(size//4097+1))[:size]
 src=s.replace(D,java_table(d,n));dst=t.replace(D,java_table(d,nxt))
 if n=='uiua':src=rustlangs.uiua_lines(src)
 if n=='rune':dst=rustlangs.uiua_lines(dst)
 b=src.encode()
 try:out=run(n,b)
 except Exception as e:
  print('FAIL',n,size,len(b),str(e)[-120:],flush=True,file=sys.stderr); raise
 if out!=dst.encode():
  print('FAIL',n,size,len(out),len(dst.encode()),sha(out),sha(dst.encode()),file=sys.stderr,flush=True)
  raise AssertionError((n,size,len(out),len(dst.encode())))
 print("ok",n,size,flush=True,file=sys.stderr)
 return f'{n} {size} {len(b)} PASS {len(out)} {sha(out)}'
def probe_anchor(row):
 import zlib
 i,a,size=row
 d=(('0123456789abcdef'*256+'X')*(size//4097+1))[:size]
 s0,s1=d[:size//2].encode(),d[size//2:].encode()
 ez=zlib.compress(b'').hex()
 slots=[ez]*(2*(i+1)+2)
 slots[2*(i+1)]=encode(2*(i+1),s0)
 slots[2*(i+1)+1]=encode(2*(i+1)+1,s1)
 tbl='X'.join(slots)
 b=(R/'build/anchors'/(a+'.in')).read_text().replace(D,tbl).encode()
 out=run(a,b)
 dst=(d[:size//2]+tbl+d[size//2:]).encode()
 if out!=dst:
  print('FAIL ANCHOR',i,a,size,len(out),len(dst),sha(out),sha(dst),file=sys.stderr,flush=True)
  raise AssertionError((i,a,size,len(out),len(dst)))
 print('ok anchor',i,a,size,flush=True,file=sys.stderr)
 return f'anchor:{a} {size} {len(b)} PASS {len(out)} {sha(out)}'
P('../../spr520/ids'+str(j)).write_text(''.join(k+'\n' for k in sorted(G)))
P('../ex'+str(j)).write_text('')
anchor_probes=[(i,g.split()[-1],size) for i,(_,g) in enumerate(full) if i>=23 and g.split()[-1] in new and g.split()[-1]!='icon' for size in (4096,65536)]
for _,a,_ in anchor_probes:seen.add(a)
with ThreadPoolExecutor(12) as pool:
 tasks=[pool.submit(probe,(x,size)) for x in windows(full) for size in ([4096,65536,1048576,2000001] if x[0] in new else [2000001])]
 tasks.extend(pool.submit(probe_anchor,ap) for ap in anchor_probes)
 assert new<=seen
 with P('../ex'+str(j)).open('w') as f,redirect_stdout(f):
  list(pool.map(lambda k:test([k]),sorted(new)))
 result=[q.result() for q in tasks]
 P('../probes'+str(j)).write_text('\n'.join(result)+'\n')
 extras=[pool.submit(probe,(x,2000001)) for x in windows(core)]
 checks=[f.result() for f in extras]
 P('../../spr520/comparison'+str(j)).write_text(''.join(x+'\n' for x in checks))
 print('COMPARISON',len(checks))
 print('PASS',len(G),sorted(new),len(result))
