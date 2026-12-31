from pathlib import Path
import json
def vezelang(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join('show "'+line+'" in console\n' for line in s[:-1].split('\n'))
wrap={'vezelang':vezelang}
rows=[('vezelang','VezeLang','vezelang',('show 6 * 7 in console\n','42\n'),('func add(x,y) => {\nreturn x + y\n}\nshow add("a","b") in console\n','ab\n'),'show "unterminated in console\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminef/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminef-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
