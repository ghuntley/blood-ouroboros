from pathlib import Path
import json
def pokh(s):
 assert s.endswith('\n') and '\r' not in s and '\t' not in s
 return ''.join('stdout('+json.dumps(l,ensure_ascii=False)+')\n' for l in s[:-1].split('\n'))
wrap={'pokh':pokh}
rows=[('pokh','Pokh','pokh',('x := 6\nstdout(sum(x, 36))','42\n'),('stdout(pow(2, 4))','16\n'),'stdout("broken)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempb/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempb-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
