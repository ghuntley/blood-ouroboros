import json
from pathlib import Path
def critter(s):
 assert s.endswith('\n') and not s[:-1].endswith('\\')
 return 'JS::log('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'critter':critter}
rows=[('critter','Critter','critter',('@def dbl := (x){ JS::+(x x) }\nJS::log(dbl(21))','42\n'),('JS::log(JS::+(#cat #dog))','catdog\n'),'JS::log(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadi/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadi-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
