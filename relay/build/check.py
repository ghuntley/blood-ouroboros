"""Verify both rosters, every logged output and both regenerated starting programs."""
import csv,hashlib,json
from test import G,R,sha
from blocks import construct
from preflight import validate
validate()
def read(p):return (R/p).read_text().splitlines()
def require(b,reason):
 if not b:raise ValueError(reason)
for l in read('assets.sha256'):
 h,p=l.split('  ',1)
 require(sha((R/p).read_bytes())==h,p)
roster=list(csv.DictReader(read('roster.csv')))
passed=read('proof/examples.txt')
require(set(passed)=={'PASS '+k for k in G} and len(passed)==len(G),'tests')
require(read('proof/mini.txt')[-1]=='COVERAGE '+str(len(G)),'mini')
for full in (False,True):
 names,seed=construct(full)
 src,manifest,name,bld=('seed.blood','manifest.json','run','full') if full else ('core.blood','core.json','core','core')
 rows=json.loads((R/manifest).read_text())
 require(names==[r['id'] for r in rows] and len(set(names))==len(rows),name)
 require(len(set(r['sha256'] for r in rows))==len(names),name)
 require(seed==(R/src).read_bytes() and sha(seed)==rows[0]['sha256'],src)
 require([r['id'] for r in roster if full or r['core_step']]==names,'CSV')
 out=[]
 for i,r in enumerate(rows):
  k=r['id']
  require(r['output_sha256']==rows[(i+1)%len(rows)]['sha256'],k)
  require(len(r['tests'])>=2 and all(r[a]==json.loads(json.dumps(b)) for a,b in G[k].items()),k)
  out.append('%03d-%s  %s'%(i+1,k,r['output_sha256']))
  if full:
   row=roster[i]
   require(row['input_sha256']==r['sha256'] and row['output_sha256']==r['output_sha256'] and row['guest_sha256']==sha((R/row['primary_guest']).read_bytes()),k)
 expected=[]
 for lap in (1,2):
  expected.extend(out)
  expected.append('PASS lap %d, %d stages, %d bytes, %s'%(lap,len(names),len(seed),sha(seed)))
 require(expected==read('proof/'+name+'.txt'),name+' replay')
 require(read('proof/'+bld+'-build.txt')[-1]=='PASS stock '+rows[0]['output_sha256'],'stock')
 print(name,len(names),len(seed),sum(r['size'] for r in rows),max(r['size'] for r in rows),sha(seed))
require(set(names)==set(G),'unused language')
comp=read('proof/comparisons.txt')
require(comp[-1]=='PASS Wasmer closure','comparisons')
lookup={r['id']:r['output_sha256'] for r in rows}
seen={'blood'}
for l in comp[:-1]:
 status,k,size,h=l.split()
 require(status=='PASS' and h==lookup[k],k)
 seen.add(k)
require(seen=={r['id'] for r in roster if r['additional_comparison']=='byte match'},'comparison roster')
print('PASS comparison entries',len(seen),'examples',sum(len(r['tests']) for r in rows))

# Check the separately recorded checks before accepting a developer release.
from blocks import order
groups=order(True)
small=read('proof/mini.txt')[:-1]
expected=[(0,['blood']+groups[1][1].split()+groups[2][0].split()+['js','grass','brainfuck'])]
for i in range(2,len(groups)-1):
 expected.append((i,groups[i][1].split()+groups[i+1][0].split()+['python']))
expected.append((0,groups[-1][1].split()+['grass','brainfuck']))
require(len(small)==len(expected),'mini loop count')
for line,(i,steps) in zip(small,expected):
 passed,slot,length,digest,ids=line.split(' ',4)
 require(passed=='PASS' and int(slot)==i and int(length)>0 and len(digest)==64 and ids.split(' -> ')==steps,'mini group '+str(i))
require(set().union(*(set(seq) for _,seq in expected))==set(G),'mini roster')
require(read('proof/rejection.txt')==['Rejected '+n+' '+op for n in ('run','core') for op in ('printf x >>next','printf x >next',': >next')],'rejection')
for file,count,verb in [('blc',30,'PASS'),('piet',5,'PASS'),('jsdiag',6,'REJECT')]:
 logs=read('proof/'+file+'.txt')
 require(len(logs)==count and all(l.startswith(verb+' ') for l in logs),file)
for key in ('java','rust'):
 logs=read('proof/'+key+'.txt')
 for manifest in ('manifest.json','core.json'):
  row=next(r for r in json.loads((R/manifest).read_text()) if r['id']==key)
  require(any(row['sha256'] in l and row['output_sha256'] in l for l in logs if l.startswith('PASS ')),key)
require(read('proof/profile.txt')==['PASS '+str(len(rows))+' '+rows[0]['sha256']],'profile closure')
for key in ('4k','64k','1m'):
 logs=read('proof/'+key+'.txt')
 ids={l.split()[0] for l in logs}
 want={k for _,group in groups for k in group.split()[:-1]}
 require(len(logs)==len(want) and ids==want,'size evidence')
 require(all(l.split()[3]=='PASS' for l in logs) if key!='1m' else True,'size check '+key)
print('PASS',len(small),'reduced loops, both handoff rejection suites and',len(want),'wrapper probe sets')
import teamjsf
require(read('proof/malformed.txt')==['PASS malformed '+r[0] for r in teamjsf.rows],'batch F rejection cases')
for name in ('full','core'):
 logs=read('proof/'+name+'-build.txt')
 observed=[l for l in logs if l.startswith('MATCH group ')]
 require(sorted(observed)==sorted('MATCH group %d to %d'%(i,(i+1)%len(groups)) for i in range(len(groups))),'parallel boundaries')
print('PASS all parallel boundaries and',len(teamjsf.rows),'additional rejection cases')
for label,bytes_in in [('4k',4096),('64k',65536),('projected',616447),('1m',1048576)]:
 probe=read('proof/'+label+'.txt')
 require(len(probe)==len(want) and {line.split()[0] for line in probe}==want,label+' coverage')
 for line in probe:
  cols=line.split()
  require(int(cols[1])==bytes_in and int(cols[2])>=bytes_in and cols[3] in ('PASS','FAIL'),label+' input')
  if cols[3]=='PASS':
   require(len(cols)==6 and int(cols[4])>=bytes_in and len(cols[5])==64,label+' digest')
print('PASS four probe sizes')
if (R/'proof/source_boundary.txt').exists():
 evidence=read('proof/source_boundary.txt')
 require(len(evidence)==9,'source boundaries')
 observed={tuple(s.split()[:3]) for s in evidence}
 require(observed=={(n,str(b),'REJECT' if b>4194304 else 'MATCH') for b in (4194303,4194304,4194305) for n in ('rego','velin','morrow')},'source boundary results')
 print('PASS three source boundaries')
if (R/'proof/capacity.json').exists():
 from capacity import capacity
 saved=json.loads((R/'proof/capacity.json').read_text())
 for variant in ('full','core'):
  current=capacity(variant=='full')
  for key in ('seed_bytes','table_bytes','groups','observed_limits'):
   require(saved[variant][key]==current[key],variant+' capacity '+key)
 print('PASS capacity accounting for both seeds')

# Bind the extra interpreter comparisons to the sources in both manifests.
for port in ('grass','subleq'):
 evidence=read('proof/'+port+'.txt')
 handoffs=[line.split() for line in evidence if line.startswith('PASS relay ')]
 require(len(handoffs)==2,port+' comparisons')
 for full,file in [(False,'core.json'),(True,'manifest.json')]:
  stages=json.loads((R/file).read_text())
  stage=next(r for r in stages if r['id']==port)
  fields=['PASS','relay',str(full),str(stage['size'])]
  if port=='grass':
   bf=next(r for r in stages if r['id']=='brainfuck')
   fields.extend([stage['sha256'],str(bf['size']),bf['sha256'],stages[0]['sha256']])
  else:fields.append(stage['output_sha256'])
  require(fields in handoffs,port+' '+file)
print('PASS Grass and SUBLEQ comparisons for both seeds')
