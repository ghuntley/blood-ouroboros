from pathlib import Path
import json
def pseudokoder(s):
 assert '"' not in s and s.endswith('\n') and '\n' not in s[:-1]
 return 'wypisz "'+s[:-1]+'"\n'
def nzr(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if ord(c)==96 or c in "\\'\"" or ord(c)<32 else c for c in s[:-1])
 return "nampilin '"+v+"'\n"
def rekhta(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'print('+" + '\"' + ".join('"'+v+'"' for v in s[:-1].split('"'))+');\n'
def lambdats(s):
 assert '`' not in s and '${' not in s and s.endswith('\n')
 return '`` + `'+s[:-1].replace('\\','\\\\')+'`\n'
wrap={'pseudokoder':pseudokoder,'nzr':nzr,'rekhta':rekhta,'lambdats':lambdats}
rows=[
 ('pseudokoder','Pseudokoder','pseudokoder',('wypisz 6*7','42\n'),('wypisz "hi"','hi\n'),'wypisz ('),
 ('nzr','Nzr-Script','nzr-script',('nampilin 6*7','42\n'),("nampilin 'hi'",'hi\n'),'nampilin ('),
 ('rekhta','Rekhta','rekhta-toyprogramminglanguage',('print(6*7);','42\n'),('print("hi");','hi\n'),'print('),
 ('lambdats','Lambda','lambda.ts',('6+7','13\n'),('`` + `hi`','hi\n'),'(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscc/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscc-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
