from pathlib import Path
import json
def eurydice(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1][:1],ensure_ascii=False)+' + '+json.dumps(s[1:-1],ensure_ascii=False)+'\n'
wrap={'eurydice':eurydice}
rows=[('eurydice','Eurydice','eurydice',('3 & 6\n','3\n'),('...[1. 2. 3]\n','6\n'),'1 + )\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminej/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminej-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
