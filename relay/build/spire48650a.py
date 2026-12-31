import json,teamjsaf
def tagged(s,t):
 x=teamjsaf.Program(t)
 if hasattr(s,'target'):x.target=s.target
 return x
def ero(s):
 assert '>' not in s and ':|:' not in s and s.endswith('\n')
 return tagged(s,':.1|::1>>"'+s[:-1]+'":|::.8|::0>>1>>1:|:\n')
def atal(s):
 parts=s.split('"')
 return tagged(s,'"34".x,'+'O.x,'.join('"'+part+'".a,o.a,' for part in parts)+'\n')
def null(s):
 assert s.endswith('\n')
 return tagged(s,'!NULL{PRNT}-:['+json.dumps(s[:-1],ensure_ascii=False)+']\n')
def mech(s):
 assert '|' not in s and s.endswith('\n')
 return tagged(s,''.join('@^:'+x+'\n' for x in s[:-1].split('\n'))+'@fin\n')
wrap=dict(ero50=ero,atal50=atal,null50=null,mech50=mech)
labels={'ero50':['Ero','Opcode registers, arithmetic, relative jumps and Lua print subset / CPython WASI'],'atal50':['A.T.A.L.','Variable, string and ASCII manipulation subset / CPython WASI'],'null50':['!NULL','Calculation, predicates, repetition and named results subset / CPython WASI'],'mech50':['MechaniQue','MPL labels, lock and key logic and action lists / CPython WASI']}
cases={
'ero50':[(':.1|::1>>7:|::.1|::2>>6:|::.4|::1>>2>>3:|::.8|::0>>1>>3:|:','42\n'),(':.1|::1>>15:|::.1|::2>>4:|::.7|::1>>2>>3:|::.8|::0>>1>>3:|:','3\n'),(':.1|::1>>"ok":|::.9|::2:|::.1|::1>>"bad":|::.8|::0>>1>>1:|:','ok\n')],
'atal50':[('"ab".a,"de".b,b,a.o.a,','abde'),('"68".a,O.a,','D'),('"base".b,(a_b)o.a,','4'),('"B".k,`k`o.k,','66')],
'null50':[('!NULL{CLCT}-:[7 * 6{name("x")}]\n!NULL{SMN}-:[x]','42\n'),('!NULL{PRNT}-:["Hi"(3t)]','HiHiHi\n'),('!NULL{IF}-:[2 > 3{PRNT{"bad"}}]\n!NULL{IF}-:[3 > 2{PRNT{"yes"}}]','yes\n')],
'mech50':[('@^+coin\n@{coin}^:shop\n@^-coin\n@{coin}^:bad\n@fin','shop\n'),('@^->go\n@^:bad\n@[go]^:done\n@fin','done\n'),('@^+a|^+b\n@{a}{b}^:open\n@fin','open\n')]}
bad={'ero50':':.99|::1:|:','atal50':'"bad".a','null50':'!NULL{BOGUS}-:[1]','mech50':'@^??\n@fin'}
def register(reg):
 for k,rev in zip(wrap,[176804,158771,174135,69690]):
  url='esolangs.org/w/index.php?title='+labels[k][0]+'&oldid='+str(rev)
  reg(k,'python',['-B','/tools/spire48650a/'+k+'.py'],cases[k]+[(wrap[k]('test\n'),'test\n')],url)
