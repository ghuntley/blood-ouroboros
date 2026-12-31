import json,orbit37a
D='__INSERT_TABLE__'
def layer(fn):
 def emit(s):
  v=fn(s)
  if isinstance(s,orbit37a.Program):
   v=orbit37a.Program(v)
   v.target=s.target
  return v
 return emit
def cool(s):
 assert ';' not in s
 return 't'+s+';'
def edited(s):
 assert '』' not in s
 return '@print!『'+s+'』'
def cpp(body):
 return '#include<stdc++++.h>\nusing namespace std;\nint func main()\n{\n'+body+'\nreturn 0;\n}'
wrap=dict(usredit38=layer(edited),cfour38=layer(lambda s:cpp('print('+json.dumps(s)+');')),infcmd38=layer(lambda s:'output '+json.dumps(s,ensure_ascii=False)+' ""'),genesis38=layer(lambda s:'𐤄𐤃𐤐𐤎 '+json.dumps(s)),meu38=layer(lambda s:'Meu! @'+json.dumps(s)+'.'),coce38=layer(cool))
records={
 'usredit38':('UserEdited','Bracket strings, join, factorial and weak factorial',205554,[('@print!factorial(6)','720'),('@print!weakfactorial(8)','840'),('@print!join (helloabcworld) (hellodefworld)','abcdef')],'@print!factorial(-1)'),
 'cfour38':('C++++','Main, integer variables, arithmetic, formatted output',125229,[(cpp('int var x; x=40+2; print.format("%d", x);'),'42'),(cpp('int var x,y; x=6; y=x*7-1;print.format("y=%d",y);'),'y=41'),(cpp('print("A"); print("B");'),'AB')],cpp('x=1;')),
 'infcmd38':('Infinite commands???','Two registers, counter, print and output',207487,[('inc\ninc\ncount\nswap\ninc\ncount\nmultiply\nsay','6\n'),('print\nhello\ndec\nnum','hello\n-1\n'),('sevenbitlimit\ninc\nnum','129\n')],'print'),
 'genesis38':('Genesis','Paleo-Hebrew names, gematria, right-associative arithmetic',101756,[('𐤄𐤃𐤐𐤎 𐤉׳ - 𐤁׳ - 𐤀׳','9'),('𐤄𐤂𐤃𐤓 𐤐𐤅 = 𐤊״𐤇 - 𐤄׳\n𐤄𐤃𐤐𐤎𐤇 𐤐𐤅','23\n'),('𐤄𐤃𐤐𐤎 "ab" + "cd"','abcd')],'𐤄𐤃𐤐𐤎 𐤀'),
 'meu38':('Meu','Named scalars and repeated-Meu arithmetic',170763,[('Meu Meu. @6. @7. @-A-. Meu! @-A-.','13'),('Meu Meu Meu. @7. @5. @-X-. Meu Meu Meu Meu Meu. @-X-. @9. @-Y-. Meu! @-Y-.','18'),('Meu! @"cat". Meu! @123.','cat123')],'Meu! @-Z-.'),
 'coce38':('Cool Cell','Byte cells, dereference, labels, zero and conditional jumps',100749,[('s1;i255;i1;zok;hbad;aok;tgood;','good'),('s1;i3;aL;t*;d1;oL;','***'),('s1;i2;r1;i7;f7tyes;hwrong;ayes;hyes;','yes')],'s30001;')}
labels={k:[v[0],v[1]+' / CPython WASI'] for k,v in records.items()}
def register(reg):
 for k,(n,_,r,tests,_) in records.items():
  reg(k,'python',['-B','/tools/arc49738a/main.py',k],tests,'esolangs.org/w/index.php?oldid='+str(r))
