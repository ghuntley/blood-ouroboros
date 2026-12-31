import re
def stack_ultimate(s):
 pieces=re.split(r'(?<=\\)(?=[ntr])',s)
 def quote(p):
  p=re.sub(r'([\\()#\[\]])',r'\\\1',p)
  return '('+p.replace('\n',r'\n').replace('\r',r'\r').replace('\t',r'\t')+') print'
 assert '　' not in s
 return ' '.join(map(quote,pieces))+'\n'
wrap={'stack_ultimate':stack_ultimate}
labels={'stack_ultimate':['Stack Ultimate','stack-community/stack-ultimate (core subset)']}
def register(reg):
 reg('stack_ultimate','teamrustnh',[],[('6 7 mul print','42'),('(Hi) println','Hi\n'),('(6 7 mul print) (0 print) true if','42'),('42 6 div print','7')],'github.com/stack-community/stack-ultimate')
