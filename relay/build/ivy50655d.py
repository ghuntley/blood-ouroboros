from arc49707a import code
import string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
names=dict(zip(alpha,string.ascii_uppercase))
def dynamic(d):return d[::-1].translate({ord(k):'>'+v for k,v in names.items()})
def byte(c):return format(ord(c),'08b')+'.'
def emit(s):
 assert s.startswith('s">dne<') and s.endswith('>niam<",;@')
 bases={c:k for c,k in zip('0123456789ABCDEF[] ;',string.ascii_lowercase)}
 defs=''.join(':'+k+'('+byte(c)+')' for c,k in bases.items())
 def call(c):return '>'+bases[c]
 for c,letter in names.items():defs+=':'+letter+'('+''.join(map(call,code(c)[::-1]))+')'
 def seg(t):return ''.join(map(call,t))
 return defs+''.join(map(byte,s[:7]))+D.join(map(seg,s[7:-10].split(D)))+'('+''.join(map(byte,s[-10:]))+')\n'
wrap={'bitqueue':emit}
labels={'bitqueue':['BitQueue','Queue of bits, named and anonymous functions, blocks and conditionals / CPython WASI']}
negative='>absent'
def register(reg):
 reg('bitqueue','python',['-B','/tools/ivy50655d/main.py'],[
 (':pair(01) >pair >pair >pair >pair .','U'),('0?(111)01100001.','a'),('1?(01000010.)','B'),("'(110)#",'110\n')],'esolangs.org/wiki/BitQueue')
