# SPDX-License-Identifier: 0BSD
import string,collections
from urllib.parse import quote
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Code(str):pass
def shift(x):return ('+' if x>=0 else '-')*abs(x)
def out(c):
 dx=ord(c)-56
 return shift(dx)+'O'+shift(-dx)
def kao(s):
 assert s.isascii()
 t=Code('+'*56+D.join(enc(x,out) for x in s.split(D))+'.')
 t.raw=s
 return t
def poly(s):
 raw=s.raw
 freq=collections.Counter(raw.replace(D,''))
 safe=[c for c in string.ascii_letters+string.punctuation if c not in abc+'~+-O.`{}'+chr(39)+chr(92)+chr(34)]
 codes=dict(zip([c for c,n in freq.most_common()],safe+['~'+c for c in safe]))
 assert len(codes)==len(freq)
 seq=D.join(t.translate(str.maketrans(codes)) for t in raw.split(D))
 rules=[(codes[c],out(c)) for c in sorted(codes,key=lambda c:(-len(codes[c]),freq[c]))]+[(c,out(c)) for c in abc]
 return '`'+'+'*56+seq+".'"+''.join(" *(`"+a+"' `"+b+"')" for a,b in rules)+' >.'
def irreg(s):
 assert '}' not in s and '\\}' not in s
 return '?*\\,~o,${'+s+'}>,l<,#{2}>,r<,#t:s>a(d=r,m1),r<,#{2}>,l<,w={c:!={sl<,2}},c;,l<,c*;,r<,w={c:!={sl<,2}},c;,?[?:{1}]!,r<,c*;'
def enc(s,f):return s.translate({ord(c):f(c) for c in set(s)})
alphabet=abc+''.join(chr(i) for i in range(128) if chr(i) not in abc)
def addr(i):return '[{}{}]'*(i//64)+'[{}]'*(i%64//32)+'[<>]'*(i%32//8)+'{}'*(i%8)
def put(c):
 return '<>['+addr(alphabet.index(c)+3)+']()'
def brack(s):
 init='{}'*8+'(<>)'+'{}'*24+'({})'+'{}'*32+'({}{})'
 init+=''.join('<>'+'{}'*ord(c)+'('+addr(i+3)+')' for i,c in enumerate(alphabet) if c in abc or c in s)
 x=Code(init+D.join(enc(t,put) for t in s.split(D))+'<{}>');x.raw=s;x.init=init
 return x
def manu(s):
 raw=s.raw
 freq=collections.Counter(raw.replace(D,'')+abc)
 pool=[c for c in string.ascii_letters+string.punctuation.replace('~','') if c not in abc+'[]{}()<>~\\"']
 codes=dict(zip([c for c,n in freq.most_common()],pool+['~'+c for c in pool]))
 assert len(codes)==len(freq)
 seq=D.join(t.translate(str.maketrans(codes)) for t in raw.split(D))
 rules=[(c,codes[c]) for c in abc]+[(codes[c],put(c)) for c in sorted(codes,key=lambda c:(-len(codes[c]),freq[c]))]
 return 'z = "'+seq+'";'+''.join('z = utils.Replace(z,"'+a+'","'+b+'",True);' for a,b in rules)+'Sibelius.MessageBox("'+s.init+'" & z & "<{}>");'
wrap=dict(kao58=kao,brack58=brack,poly58=poly,irreg58=irreg)
drivers=dict(manu31=manu)
dynamic={'brack58','kao58'}
def table(d,k):
 return enc(d,put if k=="brack58" else out)
meta={
'kao58':('(*つ▽`)っ',190907,'Accumulator increment, decrement, square and decimal or ASCII output',[('++++o.','4'),('++++++++^+O.','A'),('+++^--o','7')],'-O.'),
'brack58':('BracketsLang',127959,'Nested byte accumulators and shared RAM',[('{}{}{}()<{}>','\x03'),('{}{}{}(<>)[<>]()<{}>','\x06'),('{}{}{}{}{{}<{}>}()<{}>','\x03')],'([]}'),
'irreg58':('Irregular Expression',103052,'Bit regex checks, tape strings, conditionals and conversion',[(irreg('Code'),'Code'),("${AB}>,#t:s>a(d=r),?[?:{0}]!","1"),('#{1}>,?[?:{1}]!,?[?:{0}]!','10')],'w={c:!={sl<,2}}'),
'poly58':('Polynomix',202037,'Scalar arithmetic and list operations',[("`A' + `BC' >.",'ABC'),("`ababaxaba' *(`aba' `123') >.","123bax123"),("7 * 6 >.",'42'),('"\\65; >.; \"B >.','AB')],"3+>.")}
labels={k:[name,desc+" subset / C WASI"] for k,(name,_,desc,_,_) in meta.items()}
tests={k:t for k,(_,_,_,t,_) in meta.items()}
negative={k:n for k,(_,_,_,_,n) in meta.items()}
def register(reg):
 for k,(name,rev,*_) in meta.items():
  reg(k,'sky58031a',[k],tests[k],'esolangs.org/w/index.php?title='+quote(name.replace(' ','_'),safe='()*')+'&oldid='+str(rev))
