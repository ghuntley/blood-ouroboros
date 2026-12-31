from json import dumps
def bracmat(s):
 assert s.isascii()
 assert s.endswith(chr(10)) and chr(10) not in s[:-1]
 def token(chunk):
  return ''.join(c if c.isalnum() or c=='_' else chr(92)+c for c in chunk)
 return 'put$(str$('+' chr$34 '.join(token(x) for x in s[:-1].split(chr(34)))+' chr$10))&0'+chr(10)
wrap={'bracmat':bracmat}
labels={'bracmat':['Bracmat','BartJongejan/Bracmat']}
def register(reg):
 reg('bracmat','bracmat',[],[('out$(6*7)&0','42\n'),('out$(str$(ab cd))&0','abcd\n'),('out$(1+2*3)&0','7\n')],'github.com/BartJongejan/Bracmat')
