from collections import deque
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def carry(text,data):
 s=Source(text);s.data=data;return s
def tr(s,fn):return D.join(t.translate({i:fn(i) for i in range(128)}) for t in s.split(D))
# Reach spool values from a cleared head via NXOR and left rotation.
def shortest():
 paths={0:''}; q=deque([0])
 while q:
  n=q.popleft()
  for shift in (0,1):
   for d in range(8):
    v=(((n<<d)|(n>>(8-d))) if shift else ~(n^(d<<5)))&255
    if v not in paths:
     paths[v]=paths[n]+format(shift*64+d*8+1,'08b');q.append(v)
 assert len(paths)==256
 return [paths[i]+'1000000001000011' for i in range(256)]
bits=shortest()
def spool(s):return carry(tr(s,bits.__getitem__),s)
tname='TOPLWARLNTMIHTACAFFTPLAIHTASTNBIHTMAIAIU'
lib='#BEGINFILE\ninit lib import console => C\ninit lib import numbers => N\ninit lib import strings => S\ninit func (in: nothing, out: nothing) {\n'
def main(s):return lib+s+'\n} => main\n#ENDFILE\n'
def var(i):return "ABDEFGHIJKLMOPQRT"[A.index(chr(i))] if chr(i) in A else 'V'+str(i)
def word(i):return var(i)+','
def topl(s):
 text=s.data
 t='  init int N:Add(N:One,N:One) => Two\n  init int N:Multiply(Two,Two,Two,Two) => Sixteen\n  init int N:Multiply(Sixteen,N:Add(Two,N:One)) => Base\n  init string S:FromASCII(Base) => Zed\n  init string S:FromASCII(N:Add(Base,N:One)) => Uno\n'
 for c in sorted(set(A+text.replace(D,''))):
  t+='  init string S:Append('+','.join('Uno' if b=='1' else 'Zed' for b in bits[ord(c)])+') => '+var(ord(c))+'\n'
 return main(t+'  C:Print(S:Append('+tr(text,word)+'S:Nil))')
def address(n):return (2 if n%2==0 else 3)*n
def output(i):return 'o(%d);'%address(i)
def cword(i):return ''.join(output(ord(c)) for c in word(i))
cprefix='->(0,'+','.join(str(1.5*i) for i in range(128))+');'
def confusion(s):return carry(cprefix+tr(s,output),s)
def emanator(s):
 # A table of code addresses dispatches one input token at a time.
 text=s.data
 dictionary=['']+[cword(ord(c)) for c in A]+[output(i) for i in range(128)]+list(map(chr,range(128)))
 tape=[9,0,-1,-4,0,9,-18,0,0,8,-5,6,4,4,2,0,-9,1]+[0]*len(dictionary)
 lit=len(tape);tape.extend(range(128))
 for i,phrase in enumerate(dictionary):
  tape[18+i]=len(tape)
  for c in phrase:tape.extend([-4,lit+ord(c),1])
  tape.extend([0,5,1] if i else [-4,1,1])
 tape[4]=len(tape)
 tape.extend(146+ord(c) for c in cprefix)
 front='.'.join(map(str,tape))+'.'
 data=tr(text,lambda i:str(i+18)+'.')
 return front+data+'0'
def tokens(d):return d.translate({ord(c):str(i+1)+'.' for i,c in enumerate(A)})
chars='0123456789.-'
vnames='na ne no nu ny ma me mo mu my nae nea'.split()
def say(t):return ''.join('phe'+vnames[chars.index(c)]+' ' for c in t)
pstart=''.join(('jei'+v+' ')*ord(c) for v,c in zip(vnames,chars)).capitalize()
def phena(s):
 return carry(pstart+D.join(say(t) for t in s.split(D))+'.',s)
# SubX immediate strings are length-prefixed. A data label table contains addresses.
sx='== code 0x09000000\nEntry:\n'
end='bb 0/imm32\nb8 1/imm32\ncd 80/imm8\n'
write='bb 1/imm32\nb8 4/imm32\ncd 80/imm8\n'
def direct(t):return 'b9 "'+t+'"/imm32\n8b *ecx 2/r32\n81 0/subop/add %ecx 4/imm32\n'+write
def subx(s):
 h,f=s.data.split(D)
 alt='ABCDEFGHIJKL'
 def rep(t):return t.translate(str.maketrans(chars,alt))
 assert set(A).isdisjoint(alt)
 code=sx+direct(pstart)+'be "'+rep(h)+D+rep(f)+'"/imm32\n'+"""8b *esi 7/r32
81 0/subop/add %esi 4/imm32
$next:
0f b6 *esi 0/r32
bb Map/imm32
8b *(ebx+eax<<2) 1/r32
8b *ecx 2/r32
81 0/subop/add %ecx 4/imm32
"""+write+"""46
4f
0f 85 $next/disp32
"""+direct('.')+end+'== data 0x0a000000\nMap:\n'
 entries={**dict(zip(alt,chars)),**{c:tokens(c) for c in A}}
 code+=''.join('Part'+str(i)+'/imm32\n' if chr(i) in entries else '0/imm32\n' for i in range(128))
 for c,t in entries.items():
  x=say(t)
  code+='Part'+str(ord(c))+':\n%x/imm32\n'%len(x)+' '.join('%02x'%ord(b) for b in x)+'\n'
 return code
def table(d,k):
 if k=='boolspool':return tr(d,bits.__getitem__)
 if k=='topl62':return tr(d,word)
 if k=='confusion62':return tr(d,cword)
 if k=='emanator':return tokens(d)
 if k=='phena':return tokens(d).translate({ord(c):say(c) for c in chars})
 return d
wrap={'boolspool':spool,'topl62':topl,'confusion62':confusion,'emanator':emanator,'phena':phena,'subx62':subx}
labels={
 'boolspool':['BoolSpool','Spool, drum and track bit interpreter / C WASI'],
 'topl62':[tname,'Typed library expressions and main / C WASI'],
 'confusion62':['Confusion','Scaled register addressing and permuted operations / C WASI'],
 'emanator':['Emanator','Indirect self-modifying subtraction machine / C WASI'],
 'phena':['Phena','Syllable variables and nu loops / C WASI'],
 'subx62':['SubX','Symbolic Linux i386 assembly interpreter / C WASI']}
def line(text):return main('  C:Print('+text+')')
def program(s):return sx+s+end
tests={
 'boolspool':[('00100001 01100001 00010001 10000000','H'),('00000001 10001000','\x7f'),('00000011 01010111 10010010','>')],
 'topl62':[(line('N:Add(N:One,N:One)'),'2'),(line('N:Multiply(N:Add(N:One,N:One),N:Zero)'),'0'),(main('  init int N:Add(N:One,N:One) => Two\n  C:Print(S:FromASCII(N:Multiply(Two,Two,Two,Two,Two,Two)))'),'@')],
 'confusion62':[('0=(3);3=(7.5);*(9,0,3);on(9);','7.0'),('->(0,97.5,99);o(3);o(0);','BA'),('0=(9);3=(10.5);-(4,0,3);o(4);','*')],
 'emanator':[('4.0.65.-4.-4.2.1.-4.1.1','A'),('5.77.11.-4.0.-4.1.2.-4.4.4','B'),('6.77.10.-4.1.0.-4.-5.2.-4.5.5','C')],
 'phena':[('Neho phene.','Hello World'),('Jeina '+'jeina '*64+'phena.','A'),('Jeinu jeinu '+'jeima '*64+'pa jeima phema shanu tho.','AB')],
 'subx62':[(program(direct('Hi')),'Hi'),(program('b9 Text/imm32\nba 1/imm32\n42\n'+write)+'== data 0x0a000000\nText:\n41 42\n','AB'),(program('bf 2/imm32\n$again:\n'+direct('Q')+'4f\n0f 85 $again/disp32\n'),'QQ')]}
bad={'boolspool':'11000000','topl62':line('Unknown'),'confusion62':'o(2);','emanator':'1.2','phena':'Pa phena.','subx62':program('b9 Missing/imm32\n')}
refs={k:'esolangs.org/w/index.php?title='+labels[k][0]+'&oldid='+rev for k,rev in zip(wrap,['108761','163776','172486','204428','116885'])}
refs['subx62']='github.com/akkartik/mu/blob/28131f8afed470415f2b786e0ca943fe398b5a43/subx.md'

import json
def infal(s):
 assert s.endswith('\n')
 return 'program: assembly\nprint '+json.dumps(s[:-1])+'\n'
wrap['infal']=infal
labels['infal']=['Infal','English full sentence CNL control and integer expressions / CPython WASI']
tests['infal']=[('program: count\nvar i = 1\nwhile i < 4\n  print i * i\n  set i += 1\n','1\n4\n9\n'),('program: check\nlet a = 7\nif a > 1\n  print a * 6\n','42\n'),(infal('Hello\nWorld\n'),'Hello\nWorld\n')]
bad['infal']='program: test\nlet a = 1\nset a += 2\n'
refs['infal']='github.com/unfalltable/infal/blob/ae30e446911e7a0ca16c8a5339730974a5b2ef05/spec/infal-spec.json'
def register(reg):
 for k in wrap:
  if k=='infal':reg(k,'python',['-B','/tools/arc53862a/run.py'],tests[k],refs[k])
  elif k=='boolspool':reg(k,'sky58022d',[k],tests[k],refs[k])
  else:reg(k,'arc53862a',[k],tests[k],refs[k])
