from pathlib import Path
import json
def l0puh(s):
 assert s.endswith('\n')
 data=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27').replace('$',r'\x24').replace('#',r'\x23')
 return "print('"+data+"')\n"
wrap={'l0puh':l0puh}
rows=[('l0puh','l0puh','l0puh',('print(6 * 7)\n','42\n'),('x = 4\nprint("Value: ${x}")\n','Value: 4\n'),'print("broken)\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminee/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminee-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
