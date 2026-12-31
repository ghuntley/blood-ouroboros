from pathlib import Path
import json
def q(s):
 assert s.endswith('\n') and '${' not in s
 return json.dumps(s[:-1],ensure_ascii=False)
def sylheti(s):
 assert s.endswith('\n') and 'Q' not in s and '\n' not in s[:-1]
 v=s[:-1].replace('\\','Q').replace("'",r"\'").replace('"',r'\x22')
 return "কও('"+v+"'.replaceAll('Q','\\\\'))\n"
def cesil(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
 return ' PRINT "'+s[:-1]+'"\n HALT\n'
wrap={'ometer':lambda s:'print('+q(s)+')\n','namekian':lambda s:'print('+q(s)+');\n','cesil':cesil,'sylheti':sylheti}
rows=[
 ('ometer','Ometer','ometer',('print(6*7)','42\n'),('print("hi")','hi\n'),'print('),
 ('namekian','Namekian','namekian',('print(6*7);','42\n'),('print("hi");','hi\n'),'print('),
 ('cesil','CESIL','cesil',(' LOAD 6\n MULTIPLY 7\n OUT\n HALT\n','42\n'),(' PRINT "hi"\n HALT\n','hi\n'),' NOOP\n HALT\n'),
 ('sylheti','Sylheti','sylheti-programming-language',('কাম গুন(x) { ফিরা_দে x*৭; } কও(গুন(৬))','42\n'),('কও("hi")','hi\n'),'কও(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsby/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsby-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
