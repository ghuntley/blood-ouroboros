import json
D='__INSERT_TABLE__'
alphabet='0123456789abcdefX'
q=json.dumps
drivers={}
class Source(str):pass
def code(s,v):
 y=Source(v);y.original=getattr(s,'original',s)
 return y
def bits(s):return ''.join(f'{c:08b}' for c in s.encode('ascii'))
def bd(s):return code(s,',010,'+D.join(map(bits,s.split(D)))+';')
def pushes(s):return ''.join(str(ord(c))+';' for c in s)
def bring(s):return code(s,D.join(map(pushes,s.split(D))))
def word(s):return ' '.join('('+c+')' for c in s)
units={f'{n:X}':pushes(f'{n:04b}') for n in range(16)}
units.update(Q=pushes(',010,'),V=pushes(';'))
def hexd(s):return ' '.join(s.encode().hex().upper())+(' ' if s else '')
def cheese(s):
 a,b=s.original.split(D)
 assert bring(bd(s.original))==s
 start=''.join(c+'('+word(body)+') ' for c,body in units.items())
 return code(s,start+'Q '+hexd(a)+D+hexd(b)+'V')
def dots(s):return '.'+'.'.join(s) if s else ''
def after(s):
 assert '\n' not in s
 return code(s,'o>'+D.join(map(dots,s.split(D)))+'&')
def table(d,k):
 def entry(c):
  if k=='bdict31':return bits(c)
  if k=='bring31':return pushes(bits(c))
  if k=='cheese31':return hexd(c)
  if k=='afters31':return dots(hexd(c))
 return d.translate({ord(c):entry(c) for c in alphabet})
dynamic={'bdict31','bring31','cheese31','afters31'}
def sxp(s):
 a,b=s.split(D)
 # Oleg Kiselyov's procedure path step maps text nodes to node sets.
 lut=q(''.join(dots(hexd(chr(i))) for i in range(128)))
 converter='(lambda (c) (let ((i (* 8 (char->integer c)))) (substring '+lut+' i (+ i 8))))'
 step='(lambda (s) (list (string-append '+q(a)+' (apply string-append (map '+converter+' (string->list s))) '+q(b)+')))'
 return "((sxpath `(body *text* ,"+step+")) '(*TOP* (body "+q(D)+")))\n"
def golf(s):
 assert s.endswith('\n') and s.count('[')==s.count(']')
 return '['+s[:-1]+']'
def black(s):return '(display (EM '+q(s)+'))\n'
wrap=dict(asai31=black,minig31=golf,sxp31=sxp,afters31=after,cheese31=cheese,bring31=bring,bdict31=bd)
meta={
 'asai31':('Black (Asai)','Reflective EM levels, lexical functions and bindings','github.com/readevalprintlove/black/blob/a45193c98473004f76319a6dfe48867a11507103/black.scm'),
 'minig31':('Minigolf','Codepoint vectors, scalar operations and character output',191866),
 'sxp31':('SXPath','SXML node selection, positional and predicate filters, procedure steps','okmij.org/ftp/Scheme/SXPath.scm'),
 'afters31':('After','Directional grid, stack and character-output mode',100160),
 'cheese31':('Moar cheese :3','Instruction definitions, byte queue and dynamic dispatch',201115),
 'bring31':('Bring to another','Decimal operand stack, repeats and two output modes',172206),
 'bdict31':('BinaryDict','Assembly stack, variable dictionary, conditions and raw bit output',199920)}
labels={k:[n,desc+' subset / CPython WASI'] for k,(n,desc,r) in meta.items()}
def path(p,t):return "((sxpath '("+p+")) '("+t+"))"
tests={
 'asai31':[(black('foo'),'foo'),('(begin (define x 2) (EM (define x 7)) (display (* x (EM x))))','14'),('(display (EM ((lambda (x) (+ x 5)) 37)))','42')],
 'minig31':[('[AB]1+','BC\n'),('88*1+','A\n'),('67*','*\n'),('[OK]','OK\n')],
 'sxp31':[(path('(row 2) *text*','doc (row "first") (row "second")'),'second'),(path('row *text*','doc (row "x") (other "ignored") (row "z")'),'xz'),(path('(row (@ id)) *text*','doc (row (@ (id "1")) "a") (row "b")'),'a'),(path('// v *text*','doc (row (v "A")) (row (v "B"))'),'AB'),(path('// v *text*','doc (a (b (v "deep"))) (row (v "near"))'),'neardeep')],
 'afters31':[('o>.H.i&','Hi'),('o>v\n  .\n  A\n  &','A'),('o>7:r$_..&','.'),('o>>v\n&z.<','z')],
 'cheese31':[('a((X) (Y)) a a','XYXY'),('k((A)) (k) ()','A'),('q((B)) x(q q) x','BB'),('(H) ( ) (i)','H i')],
 'bring31':[('65 66;;','BA'),('3(67;)','CCC'),('42"%%','4242'),('65;66;','AB')],
 'bdict31':[(',010,01000001;','A'),(',100,0100;,010,100#,0010+;','B'),(',010,01000011,01000100,1?;','D'),(',010,010001011-;','E')]}
negative={'asai31':'(EM missing)','minig31':'[unclosed','sxp31':path('row','doc (row "a")'),'afters31':'o>.','cheese31':'a((B)','bring31':';','bdict31':',010,1;'}
def register(reg):
 from urllib.parse import quote
 for k,(name,_,r) in meta.items():
  ref='esolangs.org/w/index.php?title='+quote(name.replace(' ','_'))+'&oldid='+str(r) if isinstance(r,int) else r
  reg(k,'python',['-B','/tools/spr52031a/main.py',k],tests[k],ref)
