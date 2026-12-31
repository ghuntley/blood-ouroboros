import json
from urllib.parse import quote
D='__INSERT_TABLE__'
class Program(str):pass
def cap(n):
 t='l'
 for v,c in zip([64,32,24,16,8,4,1],'dgjhplt'):
  t+=c*(n//v);n%=v
 return t+'ytt'
def table(s,k):
 if k=='xxxo33':return '.zz'+':AIO.zz'.join(s)+':AIO' if s else ''
 if k=='meta33':return s.translate({n:f'o {n}\n' for n in range(128)})
 if k=='captive33':return s.translate({n:cap(n) for n in map(ord,set(s))})
 if k=='tonnyi33':return s.translate({n:f'0b0101000 0x{n*8:04x}\n' for n in range(128)})
 if k=='icea33':return s.translate({n:'{'+str(n+2)+'}{1}' for n in map(ord,set(s))})
 raise KeyError(k)
suffix={'xxxo33':'~end   \n','meta33':'x\n','captive33':''}
init=''.join(f'.{n:03d}:zz{chr(n)}' for n in range(1,128))
def program(s,k):
 assert k=='captive33' or s.isascii()
 r=Program((init if k=='xxxo33' else '')+D.join(table(x,k) for x in s.split(D))+suffix[k])
 r.raw=s;r.k=k
 return r
def box(k,op):
 text='#'+str(k)+' '+op
 bar='═'*len(text)
 return '╔'+bar+'╗\n║'+text+'║\n╚'+bar+'╝\n'
def receive(s):return 'Receive a string "'+s+'"'
def tonhead():
 def load(addr,word):
  return ''.join(f'0b0000100 0x{addr+j:04x} #{ord(c)}\n' for j,c in enumerate(word+chr(0)))
 return ''.join(load(n*8,table(chr(n),'meta33')) for n in range(128))+load(1024,'x\n')
tonstart=tonhead()
tonend='0b0101000 0x0400\n0b0000000\n'
def outer(p):
 k='icea33' if p.k=='captive33' else 'tonnyi33'
 raw=p.raw
 if k=='icea33':
  chars=sorted(set(raw+'abcdef0123456789X'))
  head=box(1,'Emit an output')+''.join(box(ord(c)+2,receive(cap(ord(c)))) for c in chars)
  tail='\n'
 else:head,tail=tonstart,tonend
 r=Program(head+D.join(table(x,k) for x in raw.split(D))+tail)
 r.raw=raw;r.head=head;r.k=k
 return r
wrap={k:lambda s,k=k:program(s,k) for k in suffix}
wrap.update(tonnyi33=outer,icea33=outer)
parents={'sammy':'xxxo33','uyirmei':'tonnyi33 meta33','jagram':'icea33 captive33'}
def dylang(s):
 assert s.endswith(chr(10))
 return 'string x = '+json.dumps(s[:-1])+chr(10)+'console.log(x)'+chr(10)
def host(p):
 k,s=p.k,p.raw
 if k=='xxxo33':
  from teamjsca import sammy
  t=sammy(s+chr(10))[12:-2]
  return "console.log("+sammy(init+chr(10))[12:-2]+'+".zz"+'+t+'.split("").join(":AIO.zz")+":AIO~end   ")'+chr(10)
 if k=='tonnyi33':
  from rubyrw import uyirmei
  t="t=(0..127).map{|i|('0b0101000 0x%04x'%(i*8))+10.chr}"+chr(10)
  return t+"அச்சு <<'TON'"+chr(10)+tonstart+"TON"+chr(10)+uyirmei(s).replace("'UY_END' }","'UY_END'.bytes.map{|n|t[n]}.join }")+"அச்சு <<'TON'"+chr(10)+tonend+"TON"+chr(10)
 if k=='icea33':
  from rubyja import jagram
  chars=sorted(set(s+'abcdef0123456789X'))
  t='t={'+','.join(str(ord(c))+"=>'"+table(c,k)+"'" for c in chars)+'}'+chr(10)
  return t+jagram(p.head)+jagram(s).replace('.chr))','.chr).codepoints.map{|i|t.fetch(i)}.join)')
 raise KeyError(k)
def icetest(ops,seq):return ''.join(box(i+1,v) for i,v in enumerate(ops))+seq
emit='Emit an output'
records={
'icea33':('Icea',154108,'framed instructions, string register, stores, addition, conditional calls',[
 (icetest([receive('3'),'Store as "a"',receive('4'),'Store as "b"','Change "a" by +"b"',emit],'{1}{2}{3}{4}{5}{6}'),'7'),
 (icetest([receive('Y'),receive('N'),'If equals string "Y", {2} Else {1}',emit],'{1}{3}{4}'),'N'),
 (icetest([receive('Q'),receive('!'),emit],'{1}{3}{3}{2}{3}'),'QQ!')],box(1,emit)+'{2}'),
'tonnyi33':('Tonnyi',int(197855),'addressed numeric memory, ALU, string and character writes',[
 ('0b0000100 0x0004 #64\n0b0001111 0x0004\n0b0100111 0x0004','A'),
 ('0b0000100 0x0010 #22\n0b0000100 0x0011 #3\n0b0001100 0x0010 0x0011\n0b0100111 0x0010','B'),
 ('0b0000100 0x0000 #67\n0b0000100 0x0001 #33\n0b0000100 0x0002 #0\n0b0101000 0x0000','C!')],'0b0100111 0xZZZZ'),

'xxxo33':('XXXoYYY',153610,'direct and indirect signed memory, ALU, skip and IO',[
 ('.060+005:AIO','A'),('#tmp:ptr.033*002;ptr.tmp:AIO','B'),('.000?067.077:AIO','C')],'.000/000'),
'meta33':('Meta-categorial',109496,'single actor, relative tape, arithmetic and ASCII',[
 ('+ 32 33 o ^0 x','A'),('* 22 3 ^ 1 o ^-1','B'),('/ 135 2 o ^0 o 33','C!')],'o ^'),
'captive33':('Captive',201792,'stack, additive constants, arithmetic and output',[
 ('ldyltyddtt','A'),('ldttyhtt tt','BB'),('ldlqtytt','C')],'tt')}
labels={k:[v[0],v[0]+' '+v[2]+' subset / QuickJS WASI'] for k,v in records.items()}
def register(reg):
 for k,(name,old,_,tests,bad) in records.items():
  ref='esolangs.org/w/index.php?title='+quote(name.replace(' ','_'))+'&oldid='+str(old)
  reg(k,'qjs',['--std','--script','/tools/arc53833a/main.js',k],tests,ref)
