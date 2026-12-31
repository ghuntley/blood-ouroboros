from pathlib import Path
import json
def helena(s):
 assert s.endswith('\n') and '"""' not in s and not s[:-1].endswith('"')
 return 'import javascript:console (console); console log """'+s[:-1]+'"""\n'
def patpat(s):
 assert s.endswith('\n') and '\\n' not in s and '\t' not in s and '\r' not in s
 return "'println("+json.dumps(s[:-1],ensure_ascii=False)+")\n"
def rpnlang(s):
 assert s.endswith('\n')
 return "> '"+s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('"',r"\{22}")+"';\n"
wrap={'helena':helena,'patpat':patpat,'rpnlang':rpnlang}
rows=[('helena','Helena','helena',('import javascript:console (console); console log [6 * 7]','42\n'),('import javascript:console (console); console log hi','hi\n'),'console log ['),('patpat','PatPat','patpat.js',("'println(6 * 7)",'42\n'),("'println(\"hi\")",'hi\n'),"'unknown(42)"),('rpnlang','RPNLang','rpnlang',('> 6 7 *;','42\n'),("> 'hi';",'hi\n'),'> (;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsdm/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsdm-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
