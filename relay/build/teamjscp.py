from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
wrap={'omlang':lambda s:'say '+q(s)+'\n','tragscript':lambda s:'puts('+q(s)+')\n'}
rows=[('omlang','OmLang','omlang',('say 6*7','42\n'),('say "hi"','hi\n'),'say ('),('tragscript','TRAGScript','tragscript',('puts(6*7)','42\n'),('puts("hi")','hi\n'),'puts(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscp/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscp-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
def tragsingle(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"','\\u0022').replace("'",'\\u0027')
 return "puts('"+t+"')\n"
wrap['tragscript']=tragsingle
