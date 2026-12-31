from json import dumps
from pathlib import Path
import json
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def kringle(s):
 return "print('"+dumps(lf(s))[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27')+"')\n"
def emesh(s):
 assert '"' not in s
 return 'out("'+lf(s)+'")\n'
wrap={'emesh':emesh,'kringle':kringle,'quill':lambda s:'print('+dumps(lf(s))+');\n','ricklang':lambda s:'wubbaLubbaDubDub('+dumps(lf(s))+')\n','koshur':lambda s:'wan('+('\"'+lf(s).replace('\\','\\\\').replace('"',r'\"')+'\"')+');\n'}
rows=[
 ('emesh','Emesh','emesh',('out(*(6,7))','42\n'),('out("hi")','hi\n'),'out('),
 ('kringle','Kringle','kringle',('print(6*7)','42\n'),("print('hi')",'hi\n'),'print('),
 ('ricklang','RickNMortyLang','ricknmortylang',('wubbaLubbaDubDub(6*7)','42\n'),('wubbaLubbaDubDub("hi")','hi\n'),'wubbaLubbaDubDub('),
 ('quill','Quill','quill',('print(6*7);','42\n'),('print("hi");','hi\n'),'print('),
 ('koshur','Koshur','koshur-lang',('wan(6*7);','42\n'),('wan("hi");','hi\n'),'wan(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbo/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbo-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
