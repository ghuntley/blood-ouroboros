import json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def table(s):
 return s.translate({i:'"'+str(i)+' ' for i in range(128)})
class Funi(str):pass
def fun(s):
 assert s.isascii()
 f=Funi(D.join(table(t) for t in s.split(D)))
 f.source=s
 return f
def rep(f):
 s=f.source
 chars=set(s.replace(D,'')+alpha)
 allowed=set(map(chr,range(33,127)))-set('/;"\'%\\'+chr(96))
 free=iter(sorted(allowed-chars))
 keys={c:c if c in allowed else next(free) for c in sorted(chars)}
 body=D.join(t.translate(str.maketrans(keys)) for t in s.split(D))
 return ''.join(k+'/outp('+table(c)+')\n' for c,k in keys.items())+'\n'+body
def kov(s):
 assert chr(96) not in s and '°' not in s
 return chr(96)+s+chr(96)
def lpeg(s):
 assert "'" not in s
 return "'' -> '"+s.replace('%','%%')+"'"
def ly(s):
 return r'\markup \column { '+' '.join(json.dumps(t) for t in s.split('\n'))+' }\n'
def ssc(s):
 assert s.endswith('\n')
 s=s[:-1]
 assert ';' not in s and '\n' not in s
 return '!'+s+';\n'
def const(s):
 assert s.endswith('\n')
 return 'QuineAvoiding("",'+json.dumps(s[:-1])+')\n\n'
def define(s):
 assert s.startswith('QuineAvoiding')
 return '#define ACTION QuineAvoiding\nACTION'+s[13:]
wrap={'defivy25':define,'constivy25':const,'sssc25':ssc,'lilypond25':ly,'lpeg25':lpeg,'kov25':kov,'rep25':rep,'funicoton':fun}
labels={
 'defivy25':['Define','Macro expansion, token paste and repeated rescans / Python WASI'],
 'constivy25':['ConstantLanguage()','Constant and conditional languages / Python WASI'],
 'sssc25':['Common-S3C','Arithmetic and text statements / Python WASI'],
 'lilypond25':['LilyPond','Text markup layout to mono-spaced plain text / Python WASI'],
 'lpeg25':['LPeg','re syntax, ordered choice and captures / Python WASI'],
 'kov25':['Kov','Stack strings, repeat and Cartesian product / Python WASI'],
 'rep25':['Replacement$','Bounded substitution and character output rules / Python WASI'],
 'funicoton':['Funicoton','Byte registers, arithmetic, conditional function and output / Python WASI']}
tests={
'defivy25':[('#define A B\n#define B hello\nA','hello'),('#define M(...) A##__VA_ARGS__\n#define AB 42\nM(B)','42'),('#define A foo\n"A" A','"A" foo')],
'constivy25':[('ConstantLanguage("abc")\nx\n','abc\n'),('QuineAvoiding("yes","no")\nyes\n','no\n'),('QuineInvoking("A","B")\nB\n','B\n'),('QuineInvoking("A","B")\nC\n','A\n')],
'sssc25':[('=6*7;','42\n'),('=3+5;!ok;','8\nok\n'),('=43-2;','41\n')],
'lilypond25':[(r'\markup \pattern #3 #X #1 "ha"','ha ha ha'),(r'\markup \concat { \char #65 "B" }','AB'),(r'\markup \column { \line { "a" "b" } "c" }','a b\nc')],
'lpeg25':[("({'a'+} {'b'}) -> '%2%1'\0aaab",'baaa'),("('z' / 'x') -> 'hit'\0x",'hit'),("{. .} {}\0xyz",'xy3')],
'kov25':[('"ab(*','ab'*40),("'x;! *".replace(' ',''),'x'*33),(chr(96)+'ab'+chr(96)+chr(96)+'12'+chr(96)+'c','a1 a2 b1 b2 ')],
'rep25':[('ab/C\nC/outp(ok)\n\nabab','okok'),('f/2/a/b\na/outp(A)\nb/outp(B)\n\naaa','BBA'),('a/bb\nb/outp(7)\n\na','77')],
'funicoton':[("=1,6 x1,7 '1",'*'),("=1,255 +1,66 '1",'A'),("=2,66 _=1,$ _'1 ==1,0,2",'B'),('"72 "105','Hi')]}
bad={'defivy25':'#define','constivy25':'QuineAvoiding("x")\na\n','sssc25':'=1/0;','lilypond25':r'\markup \line { "x"','lpeg25':"{'ab'","kov25":"*",'rep25':'x/y\n\nz','funicoton':"x3,5"}
refs={'defivy25':'Define&oldid=68203','constivy25':'ConstantLanguage()&oldid=193283','sssc25':'Common-S3C&oldid=109109','lilypond25':'lilypond.org/doc/v2.24/Documentation/notation/align','lpeg25':'LPeg&oldid=155729','kov25':'Kov&oldid=75848','rep25':'Replacement$&oldid=206585','funicoton':'Funicoton&oldid=126492'}
def register(reg):
 for n in labels:
  ref=refs[n]
  reg(n,'python',['-B','/tools/ivy50625a/'+n+'.py'],tests[n],('esolangs.org/w/index.php?title=' if 'oldid' in ref else '')+ref)
