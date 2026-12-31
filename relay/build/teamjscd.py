from pathlib import Path
import json
def masticode(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if c in "\\'\"" or ord(c) in (96,36) or ord(c)<32 else c for c in s[:-1])
 return "chaloShuruKren { dikhao('"+v+"'); basKhatam }\n"
def nikscript(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'");\n'
def atlas(s):
 assert s.endswith('\n')
 return 'print('+""" # "'" # """.join("'"+t+"'" for t in s[:-1].split("'"))+')\n'
def vilm(s):
 assert s.endswith('\n')
 parts=s[:-1].split('"')
 e='"'+parts.pop()+'"'
 for a in reversed(parts):
  assert not a.endswith('\\')
  e='{ "'+a+'" + { getm "\\"" 1 + '+e+' } }'
 return 'display '+e+'\n'
wrap={'vilm':vilm,'nikscript':nikscript,'masticode':masticode,'atlas':atlas}
rows=[
 ('vilm','Vilm','vilm',('display {6 * 7}','42\n'),('display "hi"','hi\n'),'display ('),
 ('atlas','Atlas','atlas',('print(6*7)','42\n'),('print("hi")','hi\n'),'print('),
 ('nikscript','Nikscript','nikscript',('print(6*7);','42\n'),('print("hi");','hi\n'),'print(();'),
 ('masticode','MastiCode','masticode-language',('chaloShuruKren { dikhao(6*7); basKhatam }','42\n'),('chaloShuruKren { dikhao("hi"); basKhatam }','hi\n'),'broken')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscd/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscd-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
