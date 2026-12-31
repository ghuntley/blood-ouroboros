"""Match primary packages to the lock for their specific guest."""
import csv,json,re
from pathlib import Path
from test import R,G
from esos import labels as pyset
pins=json.loads((R/'build/pins.json').read_text())['git']
def meta(row):
 k=row['id'];package=row['implementation']; guest=G[k]['vm']
 ref=row['reference'];lic='review pending';version='unresolved'
 impl=ref if any(x in ref for x in ('github.com/','gitlab.com/','npmjs.com/','git.sr.ht/')) else ''
 spec='' if impl else ref
 if k in pyset or "/tools/esohost/main.py" in G[k]["args"]:
  version='3ad535f26f053627e2a35ab407e70f39640729d4'
  lic='GPL-3.0-or-later'
 if guest.startswith('goteam'):
  for src in sorted((R/'licenses').glob('goteam*/modules.txt')):
   if not guest.startswith(src.parent.name):continue
   for l in src.read_text().splitlines():
    fields=l.split()
    if len(fields)>1 and fields[0].lower() in {package.lower(),'github.com/'+package.lower()}:
     version=fields[1];impl='https://'+fields[0]
 if guest.startswith('teamrust'):
  lock=(R/'build'/guest/'Cargo.lock')
  if lock.is_file():
   matches=re.findall(r'^name = "'+re.escape(package)+r'"\nversion = "([^"]+)"',lock.read_text(),re.M)
   if len(matches)==1:version=matches[0]
 if guest=='qjs':
  for a in G[k]['args']:
   m=re.match(r'/tools/teamjs([a-z]*)-',a)
   if not m:continue
   lock=R/'build'/('jsports'+m[1])/'package-lock.json'
   if not lock.is_file():continue
   pkg=json.loads(lock.read_text()).get('packages',{}).get('node_modules/'+package,{})
   if pkg:
    version=pkg.get('version',version)
    if pkg.get('license'):lic=str(pkg['license'])+' (npm metadata)'
    if not impl:impl='https://www.npmjs.com/package/'+package
 for item in pins.values():
  if ref.rstrip('/').lower()==item['url'].removesuffix('.git').lower():
   version=item['commit']
 if version=='unresolved':
  gitname={'bqn':'BQN','k':'ok','lil':'Decker','tcl':'picol','fennel':'Fennel','pocket':'pocketlang','basic':'my_basic','teal':'tl','moon':'moonscript','intercal':'esolang','01_':'esolang'}.get(k,k)
  if gitname in pins:
   version=pins[gitname]['commit'];impl=pins[gitname]['url']
 if guest=='qjs' and version=='unresolved':
  name={'apl':'apl','jexl':'jexl','aiscript':'@syuilo/aiscript','civet':'@danielx/civet','formula':'@adobe/json-formula','dust':'dustjs-linkedin','twig':'twig','sml':'@sosml/interpreter','shen':'shen-script','pointfree':'@thi.ng/pointfree-lang','coffee':'coffeescript','live':'livescript','rapyd':'rapydscript-ng'}.get(k,package.lower())
  data=json.loads((R/'build/pins.json').read_text())
  records=[data[group]['node_modules/'+name] for group in ['node','batch','n3'] if 'node_modules/'+name in data[group]]
  if records and all(x==records[0] for x in records):
   version,declared=records[0]
   if declared:lic=str(declared)+' (npm metadata)'
   if not impl:impl='https://www.npmjs.com/package/'+name
 if k=='tokay' and '"tokay 0.6.13"' in (R/'build/teamrusti/Cargo.lock').read_text():version='0.6.13'
 if k in ('rockstar','samarium','lissp','datalog','chef'):
  name={'rockstar':'rockstar_py','lissp':'hissp','datalog':'pydatalog','chef':'chef_lang'}.get(k,k)
  matches=[a for a in json.loads((R/'build/pins.json').read_text())['pypi'] if a.startswith(name+'-')]
  if len(matches)==1:
   version=matches[0].split('-')[1];impl='https://pypi.org/project/'+name.replace('_','-')+'/'+version+'/'
 if guest in ('govm','morego'):
  mod={'awk':'goawk','sh':'sh/v3','go':'yaegi','expr':'expr','cel':'cel-go','jsonnet':'go-jsonnet','jq':'gojq','tengo':'tengo/v2','starlark':'go.starlark.net'}.get(k,k)
  path=R/'build'/guest/'go.mod'
  if path.is_file():
   choices=[i.split()[:2] for i in path.read_text().splitlines() if len(i.split())>=2 and i.strip().split()[0].endswith(mod) and i.split()[1].startswith('v')]
   if len(choices)==1:
    m,version=choices[0];impl='https://pkg.go.dev/'+m+'@'+version
 if guest in ('rustvm','extra','pascal'):
  crate={'rego':'regorus','dhall':'serde_dhall','monkey':'monkey-evaluator','hcl':'hcl-rs'}.get(k,k)
  lock=R/'build'/guest/'Cargo.lock'
  matches=re.findall(r'^name = "'+re.escape(crate)+r'"\nversion = "([^"]+)"',lock.read_text(),re.M)
  if len(matches)==1:
   version=matches[0]
   if not impl:impl='https://crates.io/crates/'+crate+'/'+version
 if k in ('eightyone','ternlang'):
  upstream=(R/'build/teamrustl/upstream.sha256').read_text()
  match=re.search(re.escape(package)+r'-([0-9.]+)\.tar\.gz',upstream)
  if match:version=match[1]
 family='review pending' if 'review family' in row['review_notes'] else 'unclassified'
 return family,spec,impl,version,lic
