from pathlib import Path
import json
def probably(s):
 assert s.endswith('\n')
 return 'repeat 1 {print('+json.dumps(s[:-1],ensure_ascii=False)+')}\n'
wrap={'probably':probably}
rows=[('probably','Probably','probably',('let x="ok" repeat 2 {print(x)}\n','ok\nok\n'),('let x=1 x=42 print(x)\n','42\n'),'repeat 0 {print(2)}\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminel/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminel-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
