"""Record observed sizes separately from undocumented or untested maxima."""
import csv,json,sys
from test import R,command,G
from blocks import order
from portmeta import meta
def read(name):return list(csv.DictReader((R/name).open()))
roster=read('roster.csv'); prof=read('proof/profile.csv')
rows=json.loads((R/'manifest.json').read_text())
gen={}
for generated,group in order(True):
 for k in generated.split():gen[k]='generated program'
 for k in group.split():gen[k]='nested source'
 gen[group.split()[-1]]='decoder '+group.split()[-1]+'.in'
gen['grass']=gen['brainfuck']='generated program'
limits={}
for size in ('4k','64k','1m','projected'):
 for line in (R/('proof/'+size+'.txt')).read_text().splitlines():
  k,s,length,ok,*rest=line.split()
  assert (k,size) not in limits and ok in ['PASS','FAIL']
  limits[k,size]=(ok if ok=='PASS' else 'FAIL '+rest[0],int(length))
 assert {k for k,v in gen.items() if v=='nested source'}=={k for k,z in limits if z==size}
assert len(rows)==len(prof)==len(roster)
with (R/'registry.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow('id language family spec_url implementation_url family_review reference_url implementation revision licence guest_sha256 host_vm abi argv source_transport generator max_literal max_source peak_memory timeout test_cases reference_check admission_status size4KiB size64KiB size1MiB projected616447 input_bytes output_bytes seconds'.split())
 for i,(r,p,row) in enumerate(zip(roster,prof,rows),1):
  k=r['id']
  assert p['id']==k==row['id'] and int(p['step'])==i and p['output_sha256']==row['output_sha256']
  assert int(p['input_bytes'])==row['size'] and int(p['output_bytes'])==rows[i%len(rows)]['size']
  sizes=[limits.get((k,s),('n/a',0)) for s in ('4k','64k','1m','projected')]
  largest=max([row['size']]+[v for status,v in sizes if status=='PASS'])
  cmd='drivers/cc.sh '+k if k in ('c','cpp') else json.dumps([a.replace(str(R),'$root') for a in command(k)])
  if k in ('blood','wat'):cmd+=' then wasmer run --offline generated.wasm'
  family,spec,impl,revision,licence=meta(r)
  w.writerow([k,r['language'],family,spec,impl,r['review_notes'] or 'pending',r['reference'],r['implementation'],revision,licence,r['guest_sha256'],row['vm'],'Wasmer 7.6.0 (Wasm)',cmd,'stdin via driver' if k in ('c','cpp') else 'stdin',gen[k],'unknown','1048576' if k in ('morrow','rego','velin') and (R/'proof/source_boundary.txt').exists() else '>= '+str(largest),p['max_command_rss_bytes'],'90 CPU seconds per process',r['example_tests'],r['additional_comparison'],'candidate',*[x for x,_ in sizes],p['input_bytes'],p['output_bytes'],p['seconds']])
