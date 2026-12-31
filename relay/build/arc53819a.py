import string,collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def tape(d):return d.translate({i:'s'+chr(i)+'r' for i in range(128)})
def emits(d):return d.translate({i:'A%02X'%i for i in range(128)})
def dyn(d,k):
 if k=='turmin19':return tape(d)
 if k=='rogex19':return emits(tape(d))
 return d
def turmin(s):
 assert s.isascii() and not s.endswith(' ')
 x=Source(D.join(tape(t) for t in s.split(D)))
 x.raw=s
 return x
def rogex(s):
 x=Source(D.join(emits(t) for t in s.split(D))+'\n')
 x.raw=s.raw
 return x
def shiny(x):
 s=x.raw
 pool=[c for c in string.ascii_letters if c not in A+'ABCDEF']
 esc=pool.pop()
 freq=collections.Counter(s.replace(D,'')+A)
 mapping=dict(zip([c for c,n in freq.most_common()],pool+[esc+c for c in pool]+[esc+esc+c for c in pool]+[esc*3+c for c in pool]))
 assert len(mapping)==len(freq)
 body=D.join(t.translate(str.maketrans(mapping)) for t in s.split(D))
 pairs=[(c,mapping[c]) for c in A]+[(mapping[c],dyn(c,'rogex19')) for c in reversed(mapping)]
 pairs=[("["+k[0]+"]"+k[1:] if k[0] in "abcdefgh" else k,v) for k,v in pairs]
 return "src: '"+body+"'\n"+''.join("src: src.alter ~"+k+"~ '"+v+"'\n" for k,v in pairs)+'say src\n'
def ttml(s):
 assert s.isascii() and '\r' not in s
 return '^A'+s.replace('^','^^').replace('\n','^M^J')+'^B^'+chr(92)+'\n'
wrap={'ttml19':ttml,'shiny19':shiny,'rogex19':rogex,'turmin19':turmin}
labels={'ttml19':['TTML','Teletype control parser, cursor movement and plain text rendering / CPython WASI'],'shiny19':['Shiny','Scalar assignments, regular expressions and say statements / CPython WASI'],'rogex19':['Rogex','Hexadecimal memory, buffer arithmetic, loops and byte output / CPython WASI'],'turmin19':['Turmin','Unbounded symbolic tape with conditional jumps / CPython WASI']}
def register(reg):
 reg('ttml19','python',['-B','/tools/arc53819a/ttml.py'],[('a^Jb','a\n b'),('x^Vab^Bc','xa b c'),('^^^\\xa^M^Jb','^a\nb'),('^Aabc^M^Jdef','abc\ndef')],'esolangs.org/w/index.php?title=TTML&oldid=206630')
 reg('shiny19','python',['-B','/tools/arc53819a/shiny.py'],[("say 'Hello world!'","Hello world!\n"),("src: 'abcd'\ncopy: src\nsay copy.alter ~b.~ '9'","a9d\n"),("x: 99-57\nsay x",'42\n'),("say 'abcabc'.alter ~ab~ 'X'",'XcXc\n')],'rosettacode.org/mw/index.php?title=Regular_expressions&oldid=419921#Shiny')
 reg('rogex19','python',['-B','/tools/arc53819a/rogex.py'],[('941110A21','A!'),('905 301 701 501 B01 200','30'),('903E00100801F00','321'),('9ff #hello\n101','ff')],'esolangs.org/w/index.php?title=Rogex&oldid=79390')
 reg('turmin19','python',['-B','/tools/arc53819a/turmin.py'],[('sHrserslrslrsors,rs rsWrsorsrrslrsdrs!','Hello, World!'),('saja3sbsc','c'),('sb l sa r r sc','abc'),('j 2 sa sb','b')],'esolangs.org/w/index.php?title=Turmin&oldid=137991')
reject={'ttml19':'^','shiny19':'say absent','rogex19':'901e00','turmin19':'jx'}
