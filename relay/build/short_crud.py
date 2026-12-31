"""Condense repeated backslashes with standard JS string methods in CrudX."""
from json import dumps
import re
def compact(s):
 assert s.endswith('\n')
 body=s[:-1]
 def q(t):return dumps(t,ensure_ascii=False)[1:-1].replace("'",r"\'")
 old='mostrar(\''+q(body)+'\')\n'
 sizes=sorted({len(x) for x in re.findall(r'\\{3,}',body)},reverse=True)
 if not sizes:return old
 mapping={n:'~B'+str(i)+'~' for i,n in enumerate(sizes)}
 if any(k in body for k in mapping.values()):return old
 body=re.sub(r'\\{3,}',lambda m:mapping[len(m[0])],body)
 chain=''.join(".replaceAll('"+mapping[n]+"','\\\\'.repeat("+str(n)+"))" for n in sizes)
 assert '~Q~' not in body
 body=body.replace(chr(34),'~Q~')
 new="mostrar('"+q(body)+"'.replaceAll('~Q~',String.fromCharCode(34))"+chain+")\n" 
 return min(old,new,key=len).replace(chr(92)+chr(34),"'"+'+String.fromCharCode(34)+'+"'")
