import json
from collections import Counter
D='__INSERT_TABLE__'
A='0123456789abcdefX'
# Each of the six starting directions reaches (3,1,2).
header='   | O | v\n >O|O@O|>>>'
footer='$\n   | O | ^'
def program(t):return header+t+footer
def delta(n):return '+'*n+'-'*(-n)
def item(c):return chr(92)+delta(ord(c)-55)+'*'
def table(d):return d.translate({ord(c):item(c) for c in set(d)})
class Grid(str):pass
def emit(s):
 assert s.isascii()
 t=Grid(program('+'*55+'/'+D.join(map(table,s.split(D)))))
 t.raw=s;return t
def lore(s):
 chars=A+''.join(c for c,_ in Counter(s.raw.replace(D,'')).most_common() if c not in A)
 keys='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 marks=iter([x+k for x in ('','~',':','?') for k in keys])
 codes={c:c if c in A else next(marks) for c in chars}
 def q(s):return json.dumps(s).replace('$',r'\$').replace('>',r'\>')
 raw=D.join(t.translate(str.maketrans(codes)) for t in s.raw.split(D))
 out=q(raw)
 for c in reversed(chars):
  out+='.replace('+q(codes[c])+','+q(item(c))+')'
 return 'beat Start\n  "${'+q(header+'+'*55+'/')+' + '+out+' + '+q(footer)+'}"\n'
wrap={'eans62':emit}
labels={'eans62':['Eans,','Three-dimensional direction grid, plane registers and ASCII / C WASI']}
tests=[(program('+'*65+'*'),'A'),(program('+'*66+'/-*\\*'),'AB'),(program('+'*64+'v$').replace('   | O | ^','   | O | ^'+' '*65+'>+*$'),'A')]
def register(reg):
 reg('eans62','sky58062b',[],tests,'esolangs.org/w/index.php?title=Eans,&oldid=154313')
