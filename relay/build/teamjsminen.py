from pathlib import Path
import json
def ragelang(s):
 assert s.endswith('\n') and '"' not in s
 return '# print("'+s[:-1]+'")\n'
wrap={'ragelang':ragelang}
rows=[('ragelang','Ragelang','ragelang',('# x = 6 print(x * 7)\n','42\n'),('# print("hello")\n','hello\n'),'# print("bad)\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminen/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminen-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
def willet_single(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\u0022').replace("'",r'\u0027')
 return "const emit = #(msg) => console.log(msg) emit('"+t+"')\n"
