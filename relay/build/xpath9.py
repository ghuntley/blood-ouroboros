from teamjsam import D,expand
import re
def xpath(item):
 a,b=item.target.split(D)
 def encode(v):
  terms=re.split(r'(\\+)',v)
  def rle(x):
   out=''
   for i in range(10,-1,-1):
    count,x=divmod(x,4**i)
    out+=chr(97+i)*count
   return out
  return ''.join(rle(len(s)) if i%2 else ''.join(chr(65+(x&15))+chr(65+(x>>4)) for x in s.encode()) for i,s in enumerate(terms))
 def static(v):
  z=encode(v)
  x="'"+z+"'"
  for i in range(ord(max(z,default='0'))-96,0,-1):
   x="fn:replace("+x+",'"+chr(96+i)+"','"+(chr(95+i)*4 if i>1 else 'MF')+"')"
  for i in range(16):
   x="fn:replace("+x+",'"+chr(65+i)+"','"+f'{i:04b}'[::-1]+"')"
  return x
 expr="fn:translate('"+D+"','01','~z')"
 for c in '0123456789Xabcdef':
  char={'0':'~','1':'z'}.get(c,c)
  expr="fn:replace("+expr+",'"+char+"','"+expand(c)+"')"
 return "fn:concat('.-',"+static(a)+","+expr+","+static(b)+")\n"
