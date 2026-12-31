from json import dumps as q
D='__INSERT_TABLE__'
class Program(str):pass
def build(s,transform,p=''):
 assert s.isascii()
 r=Program(p+D.join(transform(x) for x in s.split(D)));r.src=getattr(s,'src',s)
 return r
def lazy(c):
 bits=bin(ord(c))[2:];prev='0';out=''
 for bit in bits:
  if bit!=prev:out+='-'
  out+='.';prev=bit
 return out+','+('-' if prev=='1' else '')
def frogtext(s):return ''.join('cr '+s[j:j+5]+'\n' for j in range(0,len(s),5))
bits=[lazy(chr(i)) for i in range(128)]
frogs=[frogtext(z) for z in bits]
ec=['OUTPUT['+str(i)+']\n' for i in range(128)]
def encode(s,lut):return s.translate(dict(enumerate(lut)))
def l(s):return encode(s,bits)
def f(s):return encode(s,frogs)
def e(s):return encode(s,ec)
table=dict(toolazy24=l,sickfrog24=f,esomachine24=e)
init=''.join(f'INDEX_STATE[1,{i}]\nINDEX_SET[{i},{i}]\n' for i in range(128))
def eso(s):return build(s,e,init)
ids=[f'c{i}' for i in range(128)]
for a,b in zip('0123456789abcdefABCDEFxyz','abcdefghijklmnopqrstuvwxy'):ids[ord(a)]=b
def gen(s):return ''.join(ids[ord(c)]+'+' for c in s)
def moby(s):
 declarations=' '.join('val '+k+' = '+q(v) for k,v in zip(ids,ec))
 prefix='module Main { '+declarations+' val () = ConsoleIO.print ('+q(init)+' + '
 t=build(s.src,gen,prefix)
 z=Program(t+'"" ) }');z.src=s.src;z.margins=(prefix,'"" ) }');return z
def planner(s):
 pre,post=s.margins
 def mapc(chars,fn,seq):
  pairs=' '.join('('+q(c)+' '+q(fn(c))+')' for c in chars)
  return '(MAPC (FUNCTION (LAMBDA (C) (PRINC (CADR (ASSOC C (QUOTE ('+pairs+'))))))) (EXPLODEC '+seq+'))'
 start=mapc(sorted(set(pre)),f,q(pre))
 body=mapc(sorted(set(s.src+'0123456789abcdefABCDEFX')),composed(f),'(THV X)')
 return '(THAND (THASSERT (MESSAGE '+q(s.src)+')) (THPROG (X) (THGOAL (MESSAGE (THV X))) '+start+' '+body+' (PRINC '+q(f(post))+')))'
def sick(s):
 x=build(s.moby,f);x.margins=s.moby.margins;return x
def lazywrap(s):
 x=build(s,l);x.moby=s;return x
wrap=dict(microplan24=planner,sickfrog24=sick,toolazy24=lazywrap,moby24=moby,esomachine24=eso)
def composed(fn):return lambda s:fn(gen(s))
table.update(moby24=gen,sickfrog24=composed(f),toolazy24=composed(l))
labels=dict(sickfrog24=['Sickfrog','Bounded text and response comparisons / C WASI'],toolazy24=['ImTooLazyToMakeAnActuallyGoodEsolang','Bit queue to Unicode / C WASI'],esomachine24=['Esomachine','Locked memory and accumulator VM / C WASI'],moby24=['Moby','Module values and ConsoleIO subset / CPython WASI'],microplan24=['microPLANNER','Fact and goal pattern search with Lisp output / CPython WASI'])
refs=dict(sickfrog24='esolangs.org/w/index.php?title=Sickfrog&oldid=144582',toolazy24='esolangs.org/w/index.php?title=ImTooLazyToMakeAnActuallyGoodEsolang&oldid=160865',esomachine24='esolangs.org/w/index.php?title=Esomachine&oldid=93575',moby24='www.ntecs.de/old-hp/uu9r/lang/html/moby.en.html',microplan24='izumi-math.jp/Y_Hayashi/resolutionprinnciple/resolutionprinnciple.pdf#page=8')
tests={
'sickfrog24':[('cr abcdef\nnl','abcde\n'),('ba\nri red\nba','True\nFalse\n'),('* Skip\nbe 1\ncr !','1\n!')],
'toolazy24':[('-..-....,','0'),('comment -.,.,','\x01\x01'),('-.-..-.-...,','H'),(lazy('π'),'π')],
'esomachine24':[('INDEX_STATE[1,1]\nINDEX_SET[1,65]\nOUTPUT[1]','A'),('HANDS_CONLANG[+,7]\nHANDS_CONLANG[*,10]\nINDEX_STATE[1,9]\nINDEX_SET[9,HANDS]\nOUTPUT[9]','F'),('INDEX_STATE[1,5]\nINDEX_SET[5,66]\nHANDS_JUMP[ZERO,5]\nOUTPUT[5]\nOUTPUT[5]','B')],
'moby24':[('module Main { val x = "A" val () = ConsoleIO.print (x + x) }','AA'),('module Main { val a = "a" + "b" val () = ConsoleIO.print a val () = ConsoleIO.print "!" }','ab!'),('module Main { val s = "hi" val t = s + " world" val () = ConsoleIO.print (t + "\\n") }','hi world\n')],
'microplan24':[('(THAND (THASSERT (MONKEY AT B)) (THGOAL (MONKEY AT (THV X))) (PRINC (THV X)))','B'),('(THAND (THASSERT (A RED)) (THASSERT (A BLUE)) (THASSERT (B BLUE)) (THGOAL (A (THV X))) (THGOAL (B (THV X))) (PRINC (THV X)))','BLUE'),('(MAPC (FUNCTION (LAMBDA (C) (PRINC (CADR (ASSOC C (QUOTE (("a" "Z") ("b" "Y"))))))) )(EXPLODEC "aba"))','ZYZ')]}
bad=dict(sickfrog24='qq',toolazy24=',',esomachine24='INDEX_SET[1,42]',moby24='module Main { val () = ConsoleIO.print x }',microplan24='(THGOAL (MISSING (THV X)))')
def register(reg):
 for k,v in tests.items():
  if k in ('moby24','microplan24'):reg(k,'python',['-B','/tools/arc53824a.py',k],v,refs[k])
  else:reg(k,'arc53824a',[k],v,refs[k])
