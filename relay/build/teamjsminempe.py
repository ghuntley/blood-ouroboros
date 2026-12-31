from pathlib import Path
import json
def meraki(s):
 assert s.endswith('\n')
 q="'" if "'" not in s else '"'
 assert q not in s
 return 'import '+q+'IO'+q+'\nIO.print('+q+s[:-1]+q+')\n'
wrap={'meraki':meraki}
rows=[('meraki','Meraki','meraki',('import "IO"\nimport "Math"\nval x = Math.sum(40,2)\nIO.print(x)\n','42\n'),('import "IO"\nval a = "World"\nIO.printf("Hello, {}",a)\n','Hello, World\n'),'import "IO"\nIO.print("missing)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempe/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempe-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
