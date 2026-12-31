from pathlib import Path
import json
def metael(s):
 assert s.endswith('\n')
 q=min(('"',"'"),key=s.count)
 body=s[:-1].replace('\\','\\\\').replace(q,'\\'+q)
 return 'function f(){'+q+body+q+'} f();\n'
wrap={'metael':metael}
rows=[('metael','metael','metael',('function twice(x){x*2} twice(21);','42\n'),('function greet(s){"Hi, "+s} greet("M");','Hi, M\n'),'function f( {')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempi/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempi-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
