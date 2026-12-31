"""Reverse and drain a stack with a conditional back edge."""
import re
def encode(s):
 assert s.isascii() and '\0' not in s
 if not s:return '# 0 drop\n'
 data=['"'+t+'"' if 32<=ord(t[0])<=126 and t[0] not in '";' else str(ord(t)) for t in re.findall(r'[^";\x00-\x1f\x7f]+|.',s,re.S)]
 return '# '+' '.join(data)+' 0 $\nwrite:\n?write putchar dup\n'
wrap={'verpnl':encode}
labels={'verpnl':['VERPNL','Local Vietnamese Extendable Reverse Polish Notation interpreter / Python WASI']}
controls=[
 ('# 6 7 * print\n','42'),
 ('# 4\ncount:\n?count dup print 1 - + dup\n','4321'),
 ('# 8 4 3 2 roll print swap print print','843'),
 ('# 2 3 + 1 xor 64 + putchar','D'),
 ('# "abc" $ putchar putchar putchar','abc'),
 ('@twice 7 1\n?end print 1\ntwice:\n# dup +\nR\nend:\n# 33 putchar','14!'),
 (encode('Hi;"Hello"\n'),'Hi;"Hello"\n')]
def register(reg):reg('verpnl','python',['-B','/tools/atlas39d/verpnl.py'],controls,'esolangs.org/w/index.php?title=VERPNL&oldid=163764')
def fakeasm(s):
 import atlas39a
 out=[]
 for i,part in enumerate(re.split('([:?])',s)):
  if i%2:out.append('LAC %d\nWCA\n'%ord(part))
  elif part:out.append(atlas39a.encode(part)[:-4])
 return ''.join(out)+'STP\n'
