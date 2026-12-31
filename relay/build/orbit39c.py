"""RHOVL maps an output operation over a list of ASCII constants."""
import re
def encode(s):
 assert s.isascii()
 if not s:return '0'
 args=['"'+x+'"' if x.isprintable() and x[0] not in '"\\' else ' '.join(str(i) for i in x.encode()) for x in re.findall(r'[^"\\\x00-\x1f\x7f]+|["\\\x00-\x1f\x7f]+',s)]
 return '['+' '.join(args)+':$]'
wrap={'rhovl':encode}
labels={'rhovl':['RHOVL','Local register, heap and single-variable interpreter / Python WASI']}
controls=[
 ("[1 2 3 4::abcd][abcd:^2:efgh][efgh:$_]",'1 4 9 16 '),
 ("0=x [3 4 5:+=x]x$'",'12'),
 ("{(1=j)(;*=j-1)j}=f 5@f$'",'120'),
 ("7(3$')$' (>3:65$)",'37A'),
 ("3=x [x;+4]x$`",'7\n'),
 (encode('A"B\\C\n'),'A"B\\C\n')]
bad=['@a','[1 2::x]','(1+2']
def register(reg):reg('rhovl','python',['-B','/tools/orbit39c/heap.py'],controls,'esolangs.org/w/index.php?title=RHOVL&oldid=86220')
