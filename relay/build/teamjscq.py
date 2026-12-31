from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False).replace('{',r'\{')
def feeny(s):
 assert '"' not in s and not s.endswith('\\')
 return 'printf("'+s+'")\n'
def luma(s):
 assert s.endswith('\n') and 'Z' not in s and 'A0A0A' not in s
 v=s[:-1].replace('\\','Z').replace('"','A0A0A').replace("'","\\'").replace('{',r'\{').replace('}',r'\}').replace('\n',r'\n')
 return "print(replace(replace('"+v+"','Z','\\\\'),'A0A0A',str([''])[1]))\n"
wrap={'luma':luma,'feeny':feeny,'vylang':lambda s:'n('+q(s)+')\n','once':lambda s:'say '+q(s).replace('}',r'\}')+'\n'}
rows=[('luma','Luma','luma-lang',('print(6*7)','42\n'),('print("hi")','hi\n'),'print(()'),('feeny','Feeny','feeny-ts',('printf(6*7)','42'),('printf("hi")','hi'),'printf(()'),('vylang','Vy','vylang',('bind x = 6\nn(x*7)','42\n'),('n("hi")','hi\n'),'n(()'),('once','Once','once',('say 6*7','42\n'),('say "hi"','hi\n'),'say (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscq/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscq-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
