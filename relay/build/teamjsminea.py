from pathlib import Path
import json
def text(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def hailey(s):return 'flow main { print '+text(s)+' }\n'
def nepdai(s):return 'Namaste Dai\nlekh '+text(s)+';\n'
wrap={'hailey':hailey,'nepdai':nepdai}
rows=[('hailey','Hailey','hailey',('flow main { let x = { n: 42 } print x.n }','42\n'),('flow main { let n = 7 if n > 3 { print "yes" } }','yes\n'),'flow main { print "x }'),('nepdai','NepDai','nepdai',('Namaste Dai\nsolti x = 6; lekh x*7;', '42\n'),('Namaste Dai\nsolti name = "Nepal"; lekh name + "!";','Nepal!\n'),'Namaste Dai\nlekh "bad;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminea/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminea-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
