import json
from pathlib import Path
def cfast(s):
 assert '\r' not in s and '>>' not in s and '<<' not in s
 return 'print("'+s.replace(';',';;').replace('"',';"').replace('\n',';n')+'")\n'
wrap={'cfast':cfast}
rows=[('cfast','Cfast','cfast',('n = 3\nloop(n):\n    print("ab")','ababab'),('animal = "cat"\nprintn(animal + "s")','cats\n'),'print("bad)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadk/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadk-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
