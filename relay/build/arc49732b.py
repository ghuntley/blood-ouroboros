
import re
def literal(s):
 return re.sub(r'([+*=()#\\])',lambda m:chr(92)+m[1],s)
def encode(s):
 assert len(s)>=4 and '__INSERT_TABLE__' not in s[:1]+s[-2:]
 return literal(s[0]+s[-1])+'+'+literal(s[-2]+s[1:-2])
controls=[('abcd+hello','aellohbcd'),('*(abcd)+e','aedcb'),('and=another','andanother'),('hdlrow olle','hello world'),(encode('abc+1234'),'abc+1234')]
bad=['*(abcd','a+']

wrap={'splitrev32':encode}
labels={'splitrev32':['Splitreverse','Split-and-reverse expression evaluator / CPython WASI']}
def register(reg):
 reg('splitrev32','python',['-B','/tools/arc49732b/main.py'],controls,'esolangs.org/w/index.php?title=Splitreverse&oldid=126136')
