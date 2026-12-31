import json
def routine(body,ext='PUTNUM'):
 return 'MODULE UNIT (MAIN = CTRL) = BEGIN ROUTINE CTRL = BEGIN EXTERNAL ROUTINE '+ext+'; '+body+' END; END ELUDOM'
def bliss(s):return routine("PUTSTR(UPLIT(%ASCIZ'"+s.replace("'","''")+"'))",'PUTSTR')+chr(10)
def daft(s):
 assert "'" not in s and '\n' not in s
 return "!var x; x = '"+s+"';"
def tg(s):return json.dumps(s).replace("'",r"\u0027")+' display;'
def tsk(s):
 assert s.endswith('\n')
 return 'O '+json.dumps(s[:-1])+';'
def mini(s):return 'print '+json.dumps(s)+'\n'
def dslx(s):return 'pub const RESULT = '+json.dumps(s)+';'
wrap={f.__name__+'47':f for f in (bliss,daft,tg,tsk,mini,dslx)}
items=[
('BLISS','en.wikipedia.org/w/index.php?oldid=1386719609','local cells, conditional and external calls',[(routine('LOCAL X; X = 7; PUTNUM(.X*6)'),'42'),(routine('PUTNUM(IF 2 GTR 3 THEN 4 ELSE 5)'),'5'),(bliss("heron's"),"heron's")],routine('PUTNUM(.Y)')),
('Daft',174754,'one-variable constraints with x query',[('!var x; 4 = x + 2;','2'),('!var x; x*2 = x+5; x=5;','5'),(daft('a;b'),'a;b')],'!var x; x=1; x=2;'),
('Tg',34716,'lazy postfix arithmetic and conditionals',[('10 20 + display newline;','30\n'),('1 1 = 2 0 / 3 cdr 10 ? display newline;;','3\n'),('3.0 4.0 *. display;','12.0')],'display'),
('Tskastic',168389,'output expressions and factorial',[('O 2^4;','16\n'),('O 5!;','120\n'),('O "abc"[1];','b\n')],'O ;'),
('Minimialized Programming Language',167687,'scalar loops and expressions',[('let x = 6\nprint x*7','42'),('let i = 0\nwhile i < 3 do\nprint i\nlet i = i+1\nend','012'),('printch 65','A')],'print a'),
('dslx','github.com/google/xls/blob/a4435354f5f2dcdaff7d2e3a28b378652df9b378/docs_src/dslx_reference.md','typed constants with RESULT projection',[('pub const RESULT = u8:255 + u8:3;','2'),('const A = "abc";\npub const RESULT = A[u32:1];','98'),('pub const RESULT = "abc" ++ "def";','abcdef')],'pub const RESULT = u8:256;')]
labels={k:[v[0],v[0]+' '+v[2]+' subset / CPython WASI'] for k,v in zip(wrap,items)}
def register(reg):
 for k,(name,ref,_,tests,_) in zip(wrap,items):
  if type(ref)==int:ref='esolangs.org/w/index.php?oldid='+str(ref)
  reg(k,'python',['-B','/tools/arc49747a/'+k[:-2]+'.py'],tests,ref)
