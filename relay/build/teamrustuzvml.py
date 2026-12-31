import re
def vml(s):
 assert s.isascii() and 'include' not in s and chr(0) not in s
 parts=re.split(r'(["\\])',s)
 body=[]
 for i,p in enumerate(parts):
  if i%2:body.append(f'0 {ord(p)} !8 0 4 syscall')
  elif p:body.append('"'+p.replace(chr(10),r'\n')+'" 1 syscall')
 return 'method main { '+' '.join(body)+' }\n'
wrap={'vml':vml}
labels={'vml':['VML','Pougher/VML']}
def register(reg):
 reg('vml','teamrustuzvml',[],[('method main { 6 7 * 0 syscall }\n','42'),('method main { 3 4 + 0 syscall }\n','7'),('method main { "Hi" 1 syscall }\n','Hi')],'github.com/Pougher/VML')
