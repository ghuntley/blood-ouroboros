import json,re
def abc(s):
 assert s.isascii()
 return re.sub(r'["\\][0-9]*' ,lambda m:''.join('\\'+str(ord(c)) for c in m[0]),s)+r"""\0
Abc!?
start;0>I
load;*I>x
stop;[x=0]0>?
write;x>!
next;I+1>I
loop;:load
"""
wrap={'abc16':abc}
labels={'abc16':['Abc!?','Independent 4096 code lines, little endian, no random or input reads / spire48616c WASI']}
negative='Abc!?\n1;:absent'
controls=[('Abc!?\nx;6*7>a\ny;a>!', '*'), ('Abc!?\nx;$41>!\ny;66>!', 'AB'), ('1234\n\\0\nAbc!?\nstart;0>I\nload;*I>x\nstop;[x=0]0>?\nwrite;x>!\nnext;I+1>I\nloop;:load\n', '1234\n')]
def register(reg):reg('abc16','spire48616c',[],controls,'esolangs.org/wiki/Abc!%3F')
