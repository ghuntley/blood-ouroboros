from pathlib import Path
import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def psoft(s):
 assert s.endswith('\n') and 'J' not in s and 'V' not in s and '\n' not in s[:-1]
 v=s[:-1].replace('\\','J').replace('"','V').replace("'","\\'")
 return "say join_words(split_words(join_words(split_words('"+v+"','J'),'\\\\'),'V'),to_json('')[0])\n"
def anikode(s):
 assert "'" not in s and s.endswith('\n')
 return "say.out('"+s[:-1]+"')\n"
def tamashii(s):
 assert s.endswith('\n')
 v=''.join('\\x%02x'%ord(c) if c in "\\'\"" or ord(c) in (96,36,123,125) or ord(c)<32 else c for c in s[:-1])
 return "kataru '"+v+"'\n"
wrap={'psoft':psoft,'anikode':anikode,'tamashii':tamashii,'sprig':lambda s:'print('+q(s)+')\n','cascade':lambda s:'console.log('+q(s)+')\n'}
rows=[
 ('sprig','Sprig','sprig',('print(6*7)','42\n'),('print("hi")','hi\n'),'print(()'),
 ('psoft','P-Soft','psoft-lang',('set n to 6\nsay n*7','42\n'),('say "hi"','hi\n'),'say ('),
 ('cascade','Cascade','cascade',('fn f(x) {return x*7}\nconsole.log(f(6))','42\n'),('console.log("hi")','hi\n'),'console.log(()'),
 ('anikode','Anikode','anikode',('say.out(6*7)','42\n'),('say.out("hi")','hi\n'),'say.out(()'),
 ('tamashii','Tamashii','tamashii',('kataru 6*7','42\n'),('kataru "hi"','hi\n'),'kataru (')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsci/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsci-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
