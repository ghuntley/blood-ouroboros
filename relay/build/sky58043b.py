import string,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Src(str):pass
def init(chars):
 ops=['jump start','b0: inc 255 return']
 for i in range(1,7):ops.append(f'b{i}: gosub b{i-1} gosub b{i-1} return')
 ops.append('start:')
 for c in chars:
  ops.extend('gosub b'+str(i) for i in range(7) if ord(c)&(1<<i))
  ops.append('swap 255 '+str(ord(c)))
 return ' '.join(ops)+' '
def table(s):return s.translate({i:f'putc {i} ' for i in range(128)})
def hard(s):
 assert s.isascii()
 chars=sorted(set(s.replace(D,A)))
 prefix=init(chars)
 t=Src(prefix+D.join(map(table,s.split(D)))+'swap 0 0')
 t.raw=s;t.start=prefix
 return t
def casl(s):
 assert '"' not in s and '\n' not in s
 first='function Startup;lbTime.display="'
 t=Src(first+s+'";end;');t.raw=s.raw;t.start=first+s.start
 return t
grammar=r'''module Stream
exports
 imports basic/Whitespace
 context-free start-symbols Program
 sorts Head Key Number Body Program
 lexical syntax
  [a-zA-Z0-9\ \;\.\:\=\"]+ -> Head
  [a-zA-Z0-9] -> Key
  [0-9]+ -> Number
 context-free syntax
  Head Body "\";end;" -> Program
  "emit(" Key* ")" -> Body
  "putc" Number Body -> Body
  "swap" Number Number -> Body
hiddens
 variables
  "K*" -> Key*'''
def spec(pre,items,body,base='swap 0 0'):
 lines=['[end] emit() = '+base]
 for i,(k,v) in enumerate(items):
  lines.append(f'[key{i}] emit({k} K*) = {v}emit(K*)')
 return grammar+'\n\n'+'equations\n'+'\n'.join(lines)+'\n\n'+pre+'emit('+body+')";end;'
def asf(t):
 keys={x:x for x in A}
 seq=[x for x in string.ascii_letters if x not in A+'Z']
 pool=iter(seq+['Z'+x for x in seq+list(A)])
 for c in sorted(set(t.raw.replace(D,''))):
  if c not in keys:keys[c]=next(pool)
 body=D.join(''.join(map(keys.get,part)) for part in t.raw.split(D))
 return spec(t.start,[(key,table(c)) for c,key in keys.items()],body)
def sample(p):return 'function Startup;'+p+';end;'
def demo(m,x):return spec('demo ',m,x)
wrap={'asfsdf43':asf,'casl43':casl,'ying43':hard}
labels={'asfsdf43':['ASF+SDF','List pattern rewrite rules over a typed concrete grammar / CPython WASI'],'casl43':['Compact Application Solution Language','CASL Startup functions, expressions and label display events / CPython WASI'],'ying43':['硬！！！','HARD global register machine, branches, loops and subroutines / CPython WASI']}
refs={'asfsdf43':'homepages.cwi.nl/~daybuild/daily-books/extraction-transformation/asfsdf/asfsdf.html','casl43':'www.caslsoft.com/docs/CASLIntro.pdf#page=12','ying43':'esolangs.org/w/index.php?title=%E7%A1%AC%EF%BC%81%EF%BC%81%EF%BC%81&oldid=179835'}
tests={'asfsdf43':[(demo([('a','putc 3 '),('b','putc 4 ')],'baa'),'demo putc 4 putc 3 putc 3 swap 0 0";end;'),(demo([('X','putc 9 putc 2 ')],'XX'),'demo putc 9 putc 2 putc 9 putc 2 swap 0 0";end;'),(demo([('Zk','putc 23 ')],'Zk'),'demo putc 23 swap 0 0";end;')],
'casl43':[(sample('lbTime.display=string(6*7,"00")'),'42'),(sample('lbTime.display="abc"+"d"'),'abcd'),('function clock;lbTime.display=string(2+3,"00");end;'+sample('clock'),'05')],
'ying43':[('inc 2 inc 2 swap 2 1 write 1','2'),('inc 1 inc 1 whilenz 1 inc 3 inc 3 dec 1 endwhile write 3','4'),('jump begin fn: inc 7 return begin: gosub fn gosub fn write 7','2'),('ifz 3 inc 9 write 9','0')]}
bad={'asfsdf43':demo([('Zk','putc 2 ')],'x'),'casl43':sample('unknown'),'ying43':'jump missing'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/sky58043b/go.py',k],tests[k],refs[k])
