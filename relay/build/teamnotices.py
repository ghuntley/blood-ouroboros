from pathlib import Path
import re,shutil,json,subprocess,sys
for n in sys.argv[1:]:
 dest=Path('licenses')/n;dest.mkdir(exist_ok=True)
 pins={}
 for pkg in json.loads(subprocess.check_output(['cargo','metadata','--locked','--offline','--manifest-path',f'build/{n}/Cargo.toml','--filter-platform','wasm32-wasip1','--format-version','1']))['packages']:
  key=pkg['name']+'-'+pkg['version']
  pins[key]=pkg['license']
  for x in Path(pkg['manifest_path']).parent.iterdir():
   if x.is_file() and re.match('^(licen[cs]e|notice|copying|copyright)([.-]|$)',x.name,re.I):
    shutil.copyfile(x,dest/(key+'-'+x.name))
 (dest/'licenses.json').write_text(json.dumps(pins,indent=2)+'\n')
