"""Crazy programs. Preserve the existing Imba conversion of the table into bits."""
import json,teamjsaf
def encode(s):
 assert s.endswith('\n')
 t=teamjsaf.Program('kirmg('+json.dumps(s[:-1],ensure_ascii=True)+')\n')
 if hasattr(s,'target'):t.target=s.target
 return t
def imba(s):
 import goteamx
 data=teamjsaf.D.join(''.join(map(teamjsaf.emit,v)) for v in s.target.split(teamjsaf.D))
 assert s.count(data)==1 and s.endswith('\n')
 a,b=s[:-1].split(data)
 literal=lambda x:'String.fromCharCode('+','.join(str(ord(c)) for c in x)+')'
 return 'console.log '+literal(a)+' + '+goteamx.single(s.target)+".split('').map(do |c| c.charCodeAt(0).toString(2).padStart(8,'0').split('').reverse().join('')).join('') + "+literal(b)+'\n'
wrap={'crazy32':encode,'imba':imba}
labels={'crazy32':['Crazy','Reverse alphabet expressions and structured statements / Python WASI']}
controls=[
 ('kirmg(s+v+o+o+l+xln+yoz+d+l+i+o+w+vcx)','hello, world!\n'),
 ('count = 6 * 7\nkirmg(z + xlo + yoz + str(count))','a: 42\n'),
 ('for count in range(3,0,-1):\n if count > 1:\n  kirmg(count)\n else:\n  kirmg(w+l+m+v)','3\n2\ndone\n'),
 ('kirmg(z,y,x,kvi)','a b c .\n'),
 (encode('a"bc\\字\n'),'a"bc\\字\n')]
bad=['kirmg(unknown)','import os','kirmg(z + 5)']
def register(reg):reg('crazy32','python',['-B','/tools/pulse32a/crazy.py'],controls,'esolangs.org/w/index.php?title=Crazy&oldid=75654')
