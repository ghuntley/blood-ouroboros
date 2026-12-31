"""Bored prints lists of ASCII values."""
import re
def encode(s):
 assert s.isascii()
 chunks=re.findall(r'[^"\\\x00-\x1f\x7f]+|["\\\x00-\x1f\x7f]+',s)
 # Build one list per segment. Print sequentially to avoid a long join tree.
 return ' '.join('print '+('"'+x+'"' if x.isprintable() and x[0] not in '"\\' else '['+','.join(map(str,x.encode()))+']') for x in chunks) or 'print ""'
wrap={'bored':encode}
labels={'bored':['Bored','Local Bored list-value interpreter / Python WASI']}
controls=[
 ('s="abc"\nprintLn num2str(s)\nprint [geti(s,2),geti(s,0)]\n','3\nca'),
 ('i=1\nwhile(i < 7) { if(i % 2 == 0) { print num2str(i) } i=i+1 }','246'),
 ('print "Hi" join [33,10]\nprint num2str([65,66]+3)','Hi!\n5'),
 ('words=[[65,66],[67]]\nprint geti(words,0) join geti(words,1)','ABC'),
 (encode('a"b\\c\n'),'a"b\\c\n')]
bad=['print missing','print geti([],4)','if(1){ print [65]']
def register(reg):reg('bored','python',['-B','/tools/orbit39b/bored.py'],controls,'esolangs.org/w/index.php?title=Bored&oldid=161481')
