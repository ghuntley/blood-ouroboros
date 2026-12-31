import atlas09b as v,re
D='__INSERT_TABLE__'
class Frame(str):pass
def ax(c):
 runs=re.findall('0*1*',format(ord(c),'021b')[::-1])
 return ''.join('1'+'2'*r.count('0')+'01'+'2'*r.count('1')+'0000' for r in reversed(runs) if r)
def cp(t):return t.translate(str.maketrans({'1':'+.-','0':'.','2':'$'}))
def table(d,k):
 fn=ax if k=='axios58022' else lambda c:cp(ax(c))
 return d[::-1].translate({ord(c):fn(c) for c in set(d)})
def axios(s):
 assert s.isascii()
 t=Frame('0000'+D.join(table(p,'axios58022') for p in s.split(D)[::-1]));t.raw=s;return t
def copy(s):
 t=Frame('^^'+D.join(map(cp,s.split(D)))+'\n');t.raw=s.raw;return t
def write(x):return 'write(l,string\'("'+x+'"));'
def loop(s,tab):
 return 'for i in s\'reverse_range loop case character\'pos(s(i)) is '+''.join('when '+str(c)+' => '+write(t) for c,t in sorted(tab.items()))+'when others => null; end case; end loop;'
def decl(s):return 'constant s : string := "'+s+'";'
def vhdl(x):
 if not hasattr(x,'raw'):return v.vhdl(x)
 raw=x.raw;abc='0123456789abcdefX'
 chars=abc+''.join(sorted(set(raw.replace(D,''))-set(abc)))
 keys=abc+''.join(chr(i) for i in range(33,127) if chr(i) not in abc+'"')
 assert len(chars)<=len(keys)
 body=D.join(t.translate(str.maketrans(chars,keys[:len(chars)])) for t in raw.split(D))
 return v.unit(write('^^....')+loop(body,{ord(k):cp(ax(c)) for k,c in zip(keys,chars)})+'writeline(output,l);',decl(body))
wrap={'axios58022':axios,'copy58022':copy}
prior={'vhdl':vhdl}
labels={'axios58022':['Axios','Bit-state transitions and little-endian Unicode output / WASI C'],'copy58022':['Copy','Two-register recursive instruction range machine with decimal output / WASI C']}
bad={'copy58022':'<5|8>','axios58022':'301','vhdl':'use textio;'}
def register(reg):
 def extend(k,vv,args,t,r):
  reg(k,vv,['-B','/tools/sky58022b/sim.py'],t+[(v.unit(loop('',{97:'1',98:'2'})+'writeline(output,l);',decl('abcab')),'2121\n')],r)
 v.register(extend)
 reg('copy58022','sky58022b',['copy'],[('++.^$-.$','2111'),('<1|1><2|2>.','000'),('-.+.-.','10'),('<2|2>.-','0')],'esolangs.org/wiki/Copy')
 reg('axios58022','sky58022b',['axios'],[('2'*21,''),('21'+'2'*20,'\x01'),('1'+'2'*21,'\0'),('0000'+ax('A'),'A')],'esolangs.org/wiki/Axios')
