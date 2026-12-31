import re, slotcodec
decoder="""funcion unpack(src) {
variable i=0
variable text=''
mientras (i<src.length) {
variable c=parseInt(src.slice(i,i+2),16)
i=i+2
si (c==0) {
variable count=parseInt(src.slice(i,i+4),16)
variable start=text.length-parseInt(src.slice(i+4,i+8),16)
text=text+text.slice(start,start+count)
i=i+8
} sino {
text=text+String.fromCharCode(c)
}
}
devolver text
}
"""
def compact(s):
 from short_crud import compact as old
 boundary='__INSERT_TABLE__'
 if not (s.isascii() and s.endswith('\n') and '\x00' not in s and s.count(boundary)==1):
  return old(s)
 token='~B'
 while token in s:token+='~'
 codes={n:token+str(n)+'~' for n in sorted({len(m[0]) for m in re.finditer(r'\\{3,}',s)})}
 def side(t):
  b=re.sub(r'\\{3,}',lambda m:codes[len(m[0])],t).encode()
  return "unpack('"+slotcodec.wide(b).hex()+"')"
 a,b=map(side,s[:-1].split(boundary))
 sub=''.join(".replaceAll('"+w+"',String.fromCharCode(92).repeat("+str(n)+"))" for n,w in codes.items())
 return decoder+"variable data="+a+"+'"+boundary+"'+"+b+"\nmostrar(data"+sub+")\n"

# The existing CrudX guest and example programs remain registered.
wrap={}
labels={}
def register(reg):pass
