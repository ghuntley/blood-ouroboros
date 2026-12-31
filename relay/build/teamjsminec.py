from pathlib import Path
import json
def kapy(s):
 assert s.endswith('\n')
 return 'fn main\n  print('+json.dumps(s[:-1],ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+')\n'
wrap={'kapy':kapy}
rows=[('kapy','Kapy-script','kapy',('fn main\n  x = 7\n  print(x * 6)\n','42\n'),('fn main\n  name = "Ada"\n  print("Hello, {name}!")\n','Hello, Ada!\n'),'fn main\n  print("broken)\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminec/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminec-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
