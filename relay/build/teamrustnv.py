import re
def iasm(s):
 chunks=re.split(r'(["\n\r])',s)
 args=' '.join(str(ord(t)) if t in ('"','\n','\r') else '"'+t+'"' for t in chunks if t)
 return 'main:\n mov cout '+args+'\n'
wrap={'iasm':iasm}
labels={'iasm':['IASM','saphirdefeu/iasm']}
def register(reg):
 reg('iasm','teamrustnv',[],[('main:\n lda #40\n add #2\n sta 0\n mov cout :0\n','*'),('main:\n mov cout 65 66 67\n','ABC'),('main:\n mov cout "a" 34 "b" 10\n','a"b\n'),('main:\n lda #50\n sub #2\n sta 7\n mov cout :7\n','0')],'github.com/saphirdefeu/iasm')
