D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def code(c):return '[01 %02X][00 01];'%ord(c)
def chex(s):
 return '<main>'+D.join(''.join(map(code,v)) for v in s.split(D))+'<end>'
def path(s):
 assert '"' not in s and '\n' not in s
 return '/"'+s+'"T\nB'
def cool(s):
 assert '"' not in s and '\n' not in s
 return 's"'+s[::-1].replace(D[::-1],D)+'",;@'
def asm(s):
 assert s.startswith('s">dne<') and s.endswith('>niam<",;@')
 import re
 z=s[7:-10][::-1].replace(D[::-1],D)
 t=''.join(chr(int(x,16)) for x in re.findall(r'\[01 (..)\]',z.split(D)[0]))+D+''.join(chr(int(x,16)) for x in re.findall(r'\[01 (..)\]',z.split(D)[1]))
 assert cool(chex(t))==s
 def q(v):return '..'.join('string.char('+str(ord(a))+')' if a in ['"',chr(10)] else '[=['+a+']=]' for a in re.findall('[^"\n]+|["\n]',v))
 return "#gen_text('s'..string.char(34,62)..'dne'..string.char(60)..(string.gsub(string.reverse("+q(t)+"),'.',function(c)return string.reverse(string.format('[01 %02X][00 01];',string.byte(c)))end))..string.char(62)..'niam'..string.char(60,34)..',;@')"
import string
def guava(s):
 return D.join(x.translate({i:("'"+chr(i)+"'@" if i!=39 else '"\'"<@') for i in range(128)}) for x in s.split(D))
har=alpha+'.\\~ "nrtisloucgmpySLEIhkjw'
har="".join(dict.fromkeys(har))
syms=''.join(c for c in string.ascii_uppercase+string.ascii_lowercase+'123456789*,.=;@?!' if c not in 'abdixpoDNXPOIRB')
assert len(har)<=len(syms) and len(set(har))==len(har)
def literal(c):return '0'+'_'*(ord(c)//10)+'i'*(ord(c)%10)+'o'
def make(c):return 'a'+literal(c)+'ab' if c!="'" else literal('"')+'a'+literal('"')+literal('<')+'b'
def mac(s):
 table={ord(a):b for a,b in zip(har,syms)}
 return s.translate({i:table.get(i,make(chr(i))) for i in range(128)})
class Link(str):pass
def gv(s):
 v=Link(guava(s));v.orig=s;return v
def yas(s):
 return D.join(map(mac,s.orig.split(D)))+'\n_: iiiiiiiiii\na: '+literal("'")+'\nb: '+literal('@')+''.join('\n'+b+': '+make(a) for a,b in zip(har,syms))+'\n'
def conv(s):
 from spire48640a import wquote
 l,r=s[:-1].split(D)
 return 's is string = "'+D+'"\n'+''.join('s = Replace(s, "'+c+'", "'+mac(c+'.')+'")\n' for c in alpha)+'Trace('+wquote(l)+' + s + '+wquote(r)+')\n'
def dyn(d,n):
 if n in ['ya07','guava07']:
  return (mac if n=='ya07' else guava)(''.join(c+'.' for c in d))
 z=d.translate({ord(c):code(c) for c in alpha})
 return z if n=='chex07' else z[::-1]
wrap=dict(asm07=asm,cool07=cool,chex07=chex,trax07=path,ya07=yas,guava07=gv)
names={
'asm07':('Asm2bf',166197,'16-bit registers, arithmetic and Lua gen_text macros / Lua WASI'),
'cool07':('Coolfudge',130297,'Eastward start, arithmetic and repeated output / CPython WASI'),
'chex07':('C-Hex',75357,'Main label, cell addressing and integer arithmetic / WASI C'),
'trax07':('Traxler',178786,'Single path 2D pipes, literal and postfix arithmetic / CPython WASI'),
'ya07':('YASBL',94947,'Stack stack, arithmetic and nonrecursive macros / CPython WASI'),
'guava07':('Guava',156901,'Bounded memory cursor, literals and indirect copies / WASI C')}
labels={k:[v[0],v[2]+' subset'] for k,v in names.items()}
tests={
'asm07':[('mov r1, 6\nmul r1, 11\nout r1','B'),('psh 64\npop r3\ninc r3\nout r3','A'),('#gen_text(string.reverse("xyz"))','zyx')],
'cool07':[('s67*.@','42'),('s65).;@','65'),('s"BA",;@','AB'),('s3qid.@','9')],
'chex07':[('<main>[04 02 06 07][00 02]<end>','42'),('<main>[01 41][05 01][04 00 $00 01][00 01]<end>','B'),('<main>[01 FF][00 00]<end>','FF')],
'trax07':[('/67*T\nB','42'),('/82=T\n|\nB','6'),('/"ok"\\\nB    _','ok')],
'ya07':[('0iii0i-O','2'),('0iiDiiOPO','42'),('vO\nv: 0iii','3'),('0iiidOO','33')],
'guava07':[('"ABC":0:@>@>@','ABC'),("'A'`9`'B'@:9:@",'BA'),("'x'>'y'<@>@",'xy')]}
negative={'asm07':'bad r1, 2','cool07':'s?','chex07':'<main>[FF 00]<end>','trax07':'/123!\nB','ya07':'h','guava07':':33'}
def register(reg):
 for k,(name,r,_) in names.items():
  base='/tools/arc49707a/'
  if k in ('chex07','guava07'):vm,args='arc49707a_cells',[k]
  elif k=='asm07':vm,args='lua',[base+'asm.lua']
  else:vm,args='python',['-B',base+('stack.py' if k=='ya07' else 'grid.py'),k]
  reg(k,vm,args,tests[k],'esolangs.org/w/index.php?title='+name+'&oldid='+str(r))
