from pathlib import Path
import csv
b=Path(__file__).resolve().parent
mame=(b/'endoh-128.txt').read_text().splitlines()
assert len(mame)==len(set(mame))==128
roster=list(csv.DictReader((b.parent/'roster.csv').open()))
names={r['language'].lower():r for r in roster}
alias={'befunge':'befunge-98','blc8':'binary lambda calculus','webassembly (text format)':'webassembly text'}
with (b.parent/'comparison.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['Endoh step','Endoh name','Ouroboros step','Ouroboros name','Relationship'])
 common=set()
 for i,ref in enumerate(mame,1):
  key=ref.lower()
  found=names.get(alias.get(key,key))
  if found:
   w.writerow([i,ref,found['full_step'],found['language'],'related label to review' if key in alias else 'same label'])
   common.add(found['id'])
  else:w.writerow([i,ref,'','','unmatched label'])
 for r in roster:
  if r['id'] not in common:w.writerow(['','',r['full_step'],r['language'],'unmatched label'])
 print('paired',len(common),'unmatched',128-len(common),len(roster)-len(common))
