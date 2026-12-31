from pathlib import Path
import json
def jam(s):
 assert s.endswith('\n') and '"' not in s and not s[:-1].endswith(chr(92))
 return '(print "'+s[:-1]+'")\n'
def una(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"','\\u0022').replace("'",'\\u0027')
 return "console.log '"+t+"'\n"
wrap={'jamlang':jam,'unafp':una}
rows=[('jamlang','jam.js','jam.js',('(print (* 6 7))','42\n'),('(print "hi")','hi\n'),'(print "bad)'),('unafp','Una','una-language',('= square -> n (* n n)\nconsole.log (square 7)','49\n'),('console.log "hi"','hi\n'),'console.log ()(')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdh/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdh-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
