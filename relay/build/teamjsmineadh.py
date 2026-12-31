import json
from pathlib import Path
def julcacds(s):
 assert s.endswith('\n') and '//' not in s and '\r' not in s
 return ''.join("Output('"+line+"')\n" for line in s[:-1].split('\n'))
wrap={'julcacds':julcacds}
rows=[('julcacds','CodeScript (Joaquín Julca)','julcacds',('let x = 6\nOutput(x * 7)','42\n'),('If(4 > 1)\nOutput("yes")\nElse\nOutput("no")\nEndIf','yes\n'),'Output("unterminated)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadh/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadh-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
