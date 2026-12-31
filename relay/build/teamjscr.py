from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def rayc(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if c in "\\'\"" or ord(c) in (96,36) or ord(c)<32 else c for c in s[:-1])
 return "imprima('"+v+"')\n"
def melayuscript(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in ('"','“','”','\n'))
 return 'cakap "'+s[:-1]+'"\n'
wrap={'vortex':lambda s:'mostrar('+q(s)+')\n','sasakscript':lambda s:'gitaq('+q(s)+')\n','melayuscript':melayuscript,'rayc':rayc}
rows=[('vortex','Vortex','vortex',('mostrar(6*7)','42\n'),('mostrar("hi")','hi\n'),'mostrar(()'),('sasakscript','Sasak Script','sasak-script',('gitaq(6*7)','42\n'),('gitaq("hi")','hi\n'),'gitaq(()'),('melayuscript','MelayuScript','melayuscript',('kejo tambah(a, b) { balek a + b }\ncakap tambah(35,7)','42\n'),('cakap "hi"','hi\n'),'cakap ('),('rayc','Rayc','compilador-rayc',('variavel numero n = 35\nimprima(n + 7)','42\n'),('imprima("hi")','hi\n'),'imprima(()')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjscr/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjscr-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
