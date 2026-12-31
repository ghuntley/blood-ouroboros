from functools import lru_cache
import teamrustdr
D='__INSERT_TABLE__'
class Program(str):pass
@lru_cache(None)
def push(n):
 assert n>0
 if n<4:return '('+'()'*n+')'
 return '('+push(n//2)+'{}'+'()'*(n%2)+')'
table={n:push(n)+' ' for n in range(1,128)}
def encode(s):
 assert s.isascii() and '\0' not in s
 return s.translate(table)
def brainflak(s):
 assert s.endswith('\n')
 x=Program(D.join(map(encode,s[:-1].split(D))))
 x.target=s[:-1]
 return x
def raku(s):
 target=s.target
 chars=sorted(set(target+'0123456789abcdefX'))
 alphabet=','.join('chr('+str(ord(c))+')' for c in chars)
 programs=','.join("'"+table[ord(c)]+"'" for c in chars)
 return teamrustdr.raku_outer(target)[:-2]+'.trans(['+alphabet+']=>['+programs+']);\n'
wrap={'brainflak':brainflak}
labels={'brainflak':['Brain-Flak','DJMcMayhem/Brain-Flak']}
def register(reg):
 reg('brainflak','ruby',['--disable-gems','/tools/rubybfk/main.rb'],[('('+'()'*65+')','A\n'),('('+'()'*33+')({}())','"\n'),(brainflak('hi!\n'),'hi!\n')],'github.com/DJMcMayhem/Brain-Flak')
