D='__INSERT_TABLE__'
def bytecode(s):
 return s.translate({i:'(outb %d)'%i for i in range(128)})
class Program(str):pass
def gisa(s):
 assert s.isascii()
 a=Program('{'+D.join(map(bytecode,s.split(D)))+'}')
 a.source=s
 return a
def portable(s):
 assert s.isascii()
 t=s.source.translate({i:'\\x%02X'%i for i in [10,13,9,34,39,92]})
 return "PROC main();DEF data:ARRAY OF CHAR, i;data := '"+t+"';Print('{');FOR i := 0 TO StrLen(data)-1 DO Print('(outb \\d)',data[i]);Print('}');ENDPROC\n"
def toka(s):
 def line(t):
  return ' " %c" 34 printf '.join('." '+p+'"' for p in t.split('"'))
 return '2 import printf\n'+' cr '.join(line(t) for t in s.split('\n'))+'\n'
def planet(s):
 assert '"' not in s
 return '"'+s+'"bku!\n'
def star(s):
 assert '"' not in s and '||' not in s
 def line(t):
  if not t:return ''
  return 'H < "'+t+'"! Size H > S! T < 0! - S - 0 T > T %10000! & WORLD < FCHRS (H)! & H < - H FCHRS (H)! && %T! '
 return 'Functions: Stuff: 1/H is chrs! 1/S, 1/T are all cplx! Text: '+'WORLD < NL! '.join(map(line,s.split('\n')))+':Endtext'
tx='define program\n [opt id] [NL]\nend define\nfunction main\n replace [program]\n  _ [opt id]\n'
def txl(s):
 assert s.endswith('\n') and s.isascii()
 parts=s[:-1].split('"')
 decl=' construct Q [charlit]\n  \'"\'\n construct Quote [id]\n  _ [unquote Q]\n'
 refs=[]
 for i,v in enumerate(parts):
  if i:refs.append('Quote')
  if not v:continue
  key='T'+str(i)
  decl+=' construct '+key+' [id]\n  _ [unquote "'+v+'"]\n'
  refs.append(key)
 return tx+decl+' by\n  '+refs[0]+''.join(' [+ '+k+']' for k in refs[1:])+'\nend function\n'
wrap=dict(portable07=portable,gisa07=gisa,toka07=toka,planet07=planet,starw07=star,txl07=txl)
labels={
 'portable07':['PortablE','Portabl E r6b character arrays, bounded iteration and formatted output subset / CPython WASI'],
 'gisa07':['Gisa','Forward brace blocks with prefix expressions and indexed cells / WASI C subset'],
 'toka07':['Toka','Toka stack words, definitions and formatted output subset / CPython WASI'],
 'txl07':['TXL','Empty-input grammar transformation, construction and token operations subset / CPython WASI'],
 'planet07':['H🌍+++','ASCII string mode, reverse, conditional clearing and loop subset / CPython WASI'],
 'starw07':['*W','CHRS, integral CPLX arithmetic and deterministic blocks subset / CPython WASI']}
refs={'portable07':'cshandley.co.uk/portable/PortablE.html#4_1','gisa07':'github.com/iczelia/asmbf/tree/3545adbc068d61e543aacc1a4c53f9ef72a0f51e/legacy/gisa','toka07':'rosettacode.org/wiki/Arithmetic/Integer?oldid=419820#Toka','txl07':'www.txl.ca/docs/TXL106ProgLang.pdf','planet07':'esolangs.org/w/index.php?title=H%F0%9F%8C%8D%2B%2B%2B&oldid=208574','starw07':'github.com/catseye/Specs-on-Spec/blob/b0cee300657222c0fb42a1f65c08a9fee81ba711/star-w/star-w.markdown'}
def e(body):return 'PROC main();'+body+';ENDPROC'
def w(body):return 'Functions: Stuff: 1/S is chrs! Text: '+body+' :Endtext'
tests={
 'portable07':[(e("Print('\\d',6*7)"),'42'),(e("DEF a:ARRAY OF CHAR, i;a := 'AB';FOR i := 0 TO 1 DO Print('\\d',a[i])"),'6566'),(e("Print('Hi!\\n')"),'Hi!\n')],
 'gisa07':[('{(outb (+ 60 5))}','A'),('{(= 3 11)(outb (* 6 [3]))}','B'),('{(outb 65)(outb 90)}','AZ')],
 'toka07':[('[ * ] is product 6 7 product . cr','42\n'),('2 import printf " %08d" 123 printf','00000123'),('10 3 mod .','1'),('." Toka" cr','Toka\n')],
 'txl07':[(tx.replace('opt id','opt number')+' by 7 [* 6] end function','42\n'),(tx+' construct T [id] _ [unquote "abc"] by T [toupper] end function','ABC\n'),(tx+' construct T [id] _ [unquote "hello"] by T [: 2 4] end function','ell\n')],
 'planet07':[('XYku!','YX'),('X0cYku!','Y'),('"abc"bku!','abc'),('ABubku!','BA')],
 'starw07':[(w('S < "abc"! WORLD < LCHRS (S)!'),'c'),(w('WORLD < "x" %300!'),'xxx'),(w('S < "ABC"! S < - S FCHRS (S)! WORLD < FCHRS(S)!'),'B'),(star('hello'),'hello')]}
negative={'portable07':e('Print(missing)'),'gisa07':'{(outb [2)}','toka07':'notaword','txl07':'function nope','planet07':'!','starw07':w('WORLD < UNKNOWN!')}
def register(reg):
 for k in labels:
  if k=='gisa07':reg(k,'ivy50607a',[],tests[k],refs[k])
  else:reg(k,'python',['-B','/tools/ivy50607a/run.py',k],tests[k],refs[k])
