from pathlib import Path
import json
def q(s,a=False):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=a)
def genzplus(s):
 assert '✨' not in s and s.endswith('\n')
 return 'spill ✨'+s[:-1]+'✨\n'
def emojasm(s):
 assert '💬' not in s and s.endswith('\n')
 return '📢 💬'+s[:-1]+'💬\n'
wrap={'genzplus':genzplus,'emojasm':emojasm,'starlight':lambda s:'print('+q(s)+')\n','kenpali':lambda s:'write('+q(s,True)+')\n'}
rows=[
 ('genzplus','genz++','genzplusplus',('spill 6 * 7','42\n'),('spill ✨hi✨','hi\n'),'spill ('),
 ('emojasm','emojasm','emojasm',('📢 6 ✖️ 7','42\n'),('📢 💬hi💬','hi\n'),'📢'),
 ('starlight','Starlight','starlight-language',('print(6*7)','42\n'),('print("hi")','hi\n'),'print('),
 ('kenpali','Kenpali','kenpali-js',('write(join(["h","i"]))','hi\n'),('write("hello")','hello\n'),'write(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscg/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscg-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
