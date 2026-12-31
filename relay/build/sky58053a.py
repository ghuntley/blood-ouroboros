# SPDX-License-Identifier: 0BSD
import json
def cay(s):
 assert "'" not in s and s.endswith('\n')
 return ''.join("PRINT '"+line+"';\n" for line in s[:-1].split('\n'))
def zap(s):
 assert s.isascii() and '\r' not in s
 return 'CRLF\n'.join('PRINTI "'+line.replace('"','""')+'"\n' for line in s.split('\n'))+'QUIT\n'
def tlv(s):
 assert s.isascii()
 return "\\m5_TLV_version 1d: tl-x.org\n\\TLV\n   $emit = 1'b1;\n   always_ff @(posedge clk) if ($emit) \\$write("+json.dumps(s.replace('%','%%'))+");\n"
wrap={'cay53':cay,'zap53':zap,'tlv53':tlv}
spec={
'cay53':('CAYLEY','For loops, integer arithmetic and print lists','files01.core.ac.uk/download/pdf/158368732.pdf#page=119',[
 ("PRINT 'Hi';",'Hi\n'),('j=2; PRINT j*21;','42\n'),('FOR i=1 TO 3 DO PRINT i; END;','1\n2\n3\n')],'PRINT missing;'),
'zap53':('Z-machine','ZAP assembly subset, 16-bit arithmetic, branch and ZSCII display','www.ifwiki.org/index.php?title=ZILF&oldid=112195',[
 ('ADD 22,20 >X\nPRINTN X\nQUIT','42'),('PRINTI "Hi"\nCRLF\nQUIT','Hi\n'),('JUMP OK\nPRINTI "not reached"\nOK: PRINTC 88\nQUIT','X')],'JUMP UNKNOWN\nQUIT'),
'tlv53':('TL-Verilog','TLV combinational signals and clocked display simulation','github.com/TL-X-org/tlv_lib/blob/f37562b4403e584d5205b5c171b5c5496d8917d2/fundamentals_lib.tlv#L284',[
 (tlv('test\n'),'test\n'),(tlv('unsafe').replace("$emit = 1'b1;","$value[5:0] = 39 + 3;\n   $emit = $value == 42;").replace('$write("unsafe")','$display("%0d", $value)'),'42\n'),(tlv('A').replace("1'b1","1'b0"),''),(tlv('abc').replace('$write("abc")','$display("%0d", $emit)'),'1\n')],tlv('z').replace('if ($emit)','if ($missing)'))}
def register(reg):
 for k,(_,_,ref,tests,_) in spec.items():reg(k,'python',['-B','/tools/sky58053a/'+k+'.py'],tests,ref)

D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
names=dict(zip(alpha,['z'+c for c in 'ABCDEFGHIJKLMNOPQ']))
def chain(s,last):
 return ''.join(c+'(' for c in s)+last+')'*len(s)
def table(d,k):
 return d.translate({ord(c):v+'(' for c,v in names.items()})+'tail'+')'*len(d) if k=='drift53' else d
def literal(s):return chain(''.join('io'[int(c)] for v in s.encode() for c in format(v,'08b')[::-1]),'list(nil ~Bit)')
def drift(s):
 a,b=s.split(D);assert s.isascii()
 cod=names.copy()
 chars='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
 for i,c in enumerate(sorted(set(a+b)-set(alpha))):
  cod[c]='y'+chars[i] if i<len(chars) else 'v'+chars[i-len(chars)]
 h='i x=list(cons(bit bit0)x);o x=list(cons(bit bit1)x);'
 for c,key in cod.items():h+=key+' x='+chain(''.join('io'[int(x)] for x in format(ord(c),'08b')[::-1]),'x')+';'
 h+='tail='+chain([cod[c] for c in b],'list(nil ~Bit)')+';main *='+chain([cod[c] for c in a],D)
 return h
def thune(s):
 import re
 a,b=s.split(D)
 def emit(t):
  assert not set(t)&set('{}"')
  return ' '.join('[{)} prin] '+str(len(x))+' loop' if x.startswith(')'*18) else '{'+x+'} prin' for x in re.split(r'(\){18,})',t) if x)
 head,tail=a.split('tail=',1)
 words=[' x=', 'x))))))));','i(', 'o(']
 changes=''
 for n,w in enumerate(words,2):
  head=head.replace(w,str(n))
  changes='{'+str(n)+'} {'+w+'} replace.all '+changes
 # The static constructor sequence is encoded as one symbol per common call.
 import collections
 def pack(t):
  if len(t)<300:return '{'+t+'} prin'
  cs='0123456789!+,-./:<>?%&='
  candidates=collections.Counter(re.findall('[yvz][a-zA-Z]\\(',t))
  code=''
  for c,(w,n) in zip(cs,candidates.most_common()):
   if n<13:break
   if c in t:continue
   t=t.replace(w,c)
   code+='{'+c+'} {'+w+'} replace.all '
  return '{'+t+'} '+code+'prin'
 rest=' '.join('[{)} prin] '+str(len(x))+' loop' if x.startswith(')'*18) else pack(x) for x in re.split(r'(\){18,})','tail='+tail) if x)
 return '{'+head+'} '+changes+'prin '+rest+' {'+D+'} dup length? swap '+''.join('{'+c+'} {'+v+'(} replace.all ' for c,v in names.items())+'prin {tail} prin [{)} prin] swap loop '+emit(b)+'\n'
wrap.update(thune53=thune,drift53=drift)
spec.update({
 'thune53':('thune','Concatenative stack, arithmetic, series replacement and blocks','svn.code.sf.net/p/urlan/code/!svn/bc/580/trunk/thune/doc/UserManual',[
 ('6 7 mul print','42\n'),('{abcab} {ab} {y} replace.all prin','ycy'),('[{X} prin] 3 loop','XXX')],'dup'),
 'drift53':('DriftLang','Bit-list constructors and typed unary function composition','esolangs.org/w/index.php?title=DriftLang&oldid=82072',[
 ('main *=list(nil ~Bit)',''),('main *='+literal('K').replace('o(','one(').replace('i(','zero(')+';zero x=list(cons(bit bit0)x);one x=list(cons(bit bit1)x)','K'),('i x=list(cons(bit bit0)x);o x=list(cons(bit bit1)x);bar='+literal('Hi')+';main *=bar','Hi')],'main *=bit bit0')
})
labels={k:[v[0],v[1]+' / CPython WASI'] for k,v in spec.items()}
