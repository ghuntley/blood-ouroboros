from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def lik(s):
 return 'yaz '+q(s).replace('{',r'\{').replace('}',r'\}')+'\n'
def usagi(s):
 return 'TSUTSU URAURA\nU~RA~ '+json.dumps(s,ensure_ascii=False)+'\nPURIT\n'
def faith(s):
 assert s.endswith('\n')
 return "print('"+s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n',r'\n')+"')\n"
wrap={'okra':lambda s:'print('+q(s)+');\n','nanoscript':lambda s:'return '+q(s)+';\n','lik':lik,'usagi':usagi,'faithmm':faith}
rows=[
 ('okra','Okra','okra',('print(6*7);','42\n'),('print("hi");','hi\n'),'print('),
 ('nanoscript','NanoScript','nanoscript',('return 6*7;','42\n'),('return "hi";','hi\n'),'return ('),
 ('usagi','Usagi','usagigo',('TSUTSU URAURA\nYAHA !! !!!\nPURIT','6'),('TSUTSU URAURA\nU~RA~ "hi"\nPURIT','hi'),'bad'),
 ('lik','Lik','lik-programming-language',('yaz 6*7','42\n'),('yaz "hi"','hi\n'),'yaz ('),
 ('faithmm','Faith--','faith--',('print(17-30)','47\n'),("print('hi')",'hi\n'),'print(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsbv/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbv-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
