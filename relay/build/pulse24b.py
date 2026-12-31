import re
def encode(s):
 codes={c:'@c'+str(ord(c)) for c in "\n\r\"'(){}"}
 ret=['Hello everyone!']+['| '+v+' is set to >'+str(ord(c)) for c,v in codes.items() if c in s]
 for piece in re.split(r'([\n\r"\'(){}])',s):
  if piece:ret.append('Say the phrase '+(codes[piece] if piece in codes else '"'+piece+'"')+'!')
 return '\n'.join(ret)+'\n'
wrap={'everybodybang':encode}
labels={'everybodybang':['Everybody!','Labels, conditions and variables subset / CPython WASI']}
def register(reg):
 reg('everybodybang','python',['-B','/tools/pulse24b.py'],[('Hello everyone!\n| @x is set to 3\n#loop:\nSay the number @x!\n- 1 @x\nQuick question, @x? If so, then:\nPlease go to #loop\nEnd','321'),('Hello everyone!\n| @z is set to >65\nSay the phrase @z!','A'),('Hello everybody!\nSay the phrase "ABC"!','ABC')],'esolangs.org/wiki/Everybody!')
