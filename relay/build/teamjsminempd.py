from pathlib import Path
import json
def nicolino(s):
 assert s.endswith('\n') and '"' not in s and not s.endswith('\\\n')
 return 'declare x = "'+s[:-1]+'"; N.main.print(x);\n'
wrap={'nicolino':nicolino}
rows=[('nicolino','N (Nicolino)','nicolino',('declare x = 5; N.main.print(x+4);','9\n'),('N.main.print("ab" & "cd");','abcd\n'),'N.main.print(;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempd/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempd-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
