from pathlib import Path
import json
def kaboom(s):
 assert s.count(chr(10))==1 and s.endswith(chr(10)) and not set(s)&set(';$') and not s.startswith(' ')
 return 'say '+s.replace('\\','\\\\')
wrap={'kaboom':kaboom}
rows=[('kaboom','Kaboom Scripting Language','kaboom',('for i in range 3 do say $i\n','0\n1\n2\n'),('say Hello; say there\n','Hello\nthere\n'),'say $missing\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminek/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminek-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
