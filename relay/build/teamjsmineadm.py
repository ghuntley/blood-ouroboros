import json
from pathlib import Path
def darijascript(s):
 assert s.endswith('\n')
 return 'tbe3('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'darijascript':darijascript}
rows=[('darijascript','DarijaScript','darijascript',('bdl x = 6; tbe3(x * 7);','42\n'),('ila (4 > 1) { tbe3("yes"); }','yes\n'),'tbe3(2 + );')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadm/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadm-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
