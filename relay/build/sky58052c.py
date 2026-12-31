D='__INSERT_TABLE__'
digits='0123456789abcdefX'
class Code(str):pass
def b(i):return format(i,'b') if i else ''
def encode(s):return s.translate({ord(c):'.'+b(digits.index(c))+'.' for c in digits})
def dfa(s):
 assert s.isascii() and s.count(D)==1 and s[0]!='_' and s[-1]!='_'
 pre,post=s[1:].split(D)
 assert pre and post
 alphabet=digits+''.join(sorted(set(s)-set(digits)))
 index={c:b(i) for i,c in enumerate(alphabet)}
 tokens={ord(c):'.'+index[c]+'.' for c in alphabet}
 edges={}
 for chunk in [s[:1]+pre,post]:
  for x,y in zip(chunk,chunk[1:]):edges.setdefault(x,set()).add(y)
 for x in pre[-1]+digits:edges.setdefault(x,set()).update(digits+post[:1])
 header=''
 for x in dict.fromkeys(s.replace(D,digits)):
  header+=('..' if x==s[-1] else '.')+b(ord(x))+'.'
  for y in sorted(edges.get(x,[])):header+='-'+index[y]+'-'+b(ord(y))+'-'
 header+='!'
 t=Code(header+pre.translate(tokens)+D+post.translate(tokens))
 t.header=header;t.lookup={chr(k):v for k,v in tokens.items()};t.payload=s[1:]
 return t
wrap={'dfa52':dfa}
labels={'dfa52':['DFA-er','State declarations, binary transitions and accepting-path output / CPython WASI']}
controls=[('.1000001.--1000010-..1000010.!..','AB'),('.1000001.--1000010-..1000010.-1-1000001-!.. .1.',''),('..1000011.-1-1000011-!.1..1.','CCC'),('.1000001.--1000010---1000011-..1000011.!..','AC')]
negative='..1010.!-'
def register(reg):reg('dfa52','python',['-B','/tools/sky58052c/run.py'],controls,'esolangs.org/wiki/DFA-er')
