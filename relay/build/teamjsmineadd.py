import json
from pathlib import Path
def crudx(s):
 assert s.endswith('\n')
 return 'mostrar('+"'" + json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace("'",r"\'") + "'"+')\n'
wrap={'crudx':crudx}
rows=[('crudx','CrudX','crudx',('funcion doble(x) { devolver x*2 } mostrar(doble(21))','42\n'),('variable x = 3\nmientras (x > 0) { mostrar(x)\nx=x-1 }','3\n2\n1\n'),'mostrar("unterminated)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadd/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadd-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
