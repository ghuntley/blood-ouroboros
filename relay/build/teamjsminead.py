import json
from pathlib import Path
def alia(s):
 assert s.startswith('"') and s.endswith('"\n') and not any(c in s[1:-2] for c in ('"', '\n', '\\'))
 return 'output '+s[:-1]+';\n'
wrap={'alia':alia}
rows=[('alia','Alia','alia',('int twice(int x){return x*2;} output twice(21);','42\n'),('int x; x=1; while(x<4){output x; x=x+1;}','1\n2\n3\n'),'output ;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminead/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminead-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
