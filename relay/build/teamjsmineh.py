from pathlib import Path
import json
def marder(s):
 assert s.endswith('\n') and '"' not in s
 return 'print "'+s[:-1]+'";\n'
wrap={'marder':marder}
rows=[('marder','Marder','marder',('func twice(x) { x * 2; }; print twice(21);\n','42\n'),('let mut x = 5; x = x + 2; print x;\n','7\n'),'print "broken;\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineh/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineh-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
def vladx(s):
 assert s.endswith('\n')
 payload=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27').replace('{',r'\x7b')
 return "печать('"+payload+"');\n"
