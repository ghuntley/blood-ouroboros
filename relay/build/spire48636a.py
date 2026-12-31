import json,re
def pey(s):
 assert s.endswith('\n') and "'" not in s and '\n' not in s[:-1]
 return "chaap '"+s[:-1]+"';\n"
def yu(s):
 assert s.endswith('\n')
 x=json.dumps(s[:-1]).replace("'",r'\u0027').replace(';',r'\u003b').replace('\\\\',r'\u005c')
 return '输出'+x+' \n'
def ete(s):
 assert s.endswith('\n') and ';' not in s and '\n' not in s[:-1] and s[0]!='"' and s[-2]!='"'
 return 'INIT: "'+s[:-1]+'"\nRULES:\n'+s[0]+' -> !!\n'
def clean(s):
 assert s.endswith('\n') and "'" not in s and '\\n' not in s
 return "include node-core\nmain = putLine '"+s[:-1].replace('\n',r'\n')+"'\n"
def total(s):
 return '(display '+json.dumps(s).replace("'",r'\u0027')+')\n'
def lak(s):
 assert '"""' not in s and not s.startswith('"') and not s.endswith('"')
 return '/ """'+s+'"""\n'
def tarski(s):
 d=0
 for b in re.findall(r'[\[\]]',s):
  d+=1 if b=='[' else -1
  assert d>=0
 assert d==0
 return '['+s+']\n'
wrap={'peylang':pey,'yuandan':yu,'etelp':ete,'cleanlang':clean,'totallistp':total,'lakshayati':lak,'tarski':tarski}
labels={k:[v,impl+' / CPython WASI'] for k,v,impl in [
 ('totallistp','Total LISTP','Arity overload, arithmetic and bounded iteration subset'),
 ('lakshayati','Lakshayati','Global strings, concatenation and evaluation'),
 ('tarski','Tarski','Quotation combinators returning final stack top'),
 ('peylang','Peylang','Variables, arithmetic and while subset'),
 ('cleanlang','cleanlang','Scalar recursive pattern equations and putLine subset'),
 ('etelp','Ételp moc gniruttéy gnitir wérgnirts','Prefix rewriting, wildcard and output subset'),
 ('yuandan','元旦','Variables, expressions and control subset')]}
tests={
'totallistp':[('{def a 2} {def+ (a x) (* a x)} (display (a 6))','12'),('[repeat 2 {display "yes"}]','yesyes'),('(dotimes [n 3] (display (+ n 1)))','123'),('(display (/ 6 0))','0')],
'lakshayati':[('a "ok"\n/ a a','okok'),('a "b \'hey\'"\na\n/ b','hey'),("x 'X'\nx x 'Y'\n/ x",'XY')],
'tarski':[('[a][b]~*','ba'),('[x]!*','xx'),('[q]!\'?', 'q'),('[u][[v]*]'+chr(96),'uv')],
'peylang':[("chiz n = 0; ta n < 3 { chaap n; n += 1; }","0\n1\n2\n"),("chaap andaze('abc');","3\n"),("agar 2 < 4 { chaap 3*2; }","6\n")],
'cleanlang':[("include node-core\nfactorial 1 = 1\nfactorial n = n * factorial (n - 1)\nmain = putLine (factorial 5)","120\n"),("include node-core\nmain = putLine ('ab' ++ 'cd')","abcd\n"),("include node-core\ntwice x = x + x\nmain = putLine (twice 3)","6\n")],
'etelp':[('INIT: "aab"\nRULES:\naa -> x\nx -> !!','xb\n'),('INIT: "xyz"\nRULES:\nx*z -> #1\ny -> !A','A'),('INIT: "start"\nRULES:\nstart -> !Y!e!s','Yes')],
'yuandan':[('重复执行3次{输出"Hi"}','Hi\nHi\nHi\n'),('声明一个名为n的变量并将其赋值为7\n将n赋值为n乘3\n输出n','21\n'),('如果5大于2那么{输出1}','1\n')]}
bad={'totallistp':'(display 1]','lakshayati':'/ undefined','tarski':'[a','peylang':'chaap no;','cleanlang':'include node-core\nmain = putLine never','etelp':'INIT: x\nRULES:\n?','yuandan':'输出s'}
def register(reg):
 from urllib.parse import quote
 for k,(name,_) in labels.items():
  ref={'peylang':'github.com/amiremohamadi/peylang','cleanlang':'www.npmjs.com/package/cleanlang/v/0.3.1'}.get(k,'esolangs.org/wiki/'+quote(name.replace(' ','_')))
  reg(k,'python',['-B','/tools/spire48636a/run.py',k],tests[k],ref)
