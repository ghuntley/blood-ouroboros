import re
def nqt(s):
 assert s.endswith('\n')
 def encode(t):
  if len(t)>1 and "'" not in t and re.search('[a-zA-Z_]',t):return "'"+t+"'"
  return ' '.join(str(ord(c)) for c in t)
 return ' '.join(encode(t) for t in re.findall(r"[^'\n]+|['\n]",s[:-1]))+' 0\n'
wrap={'nqt':nqt}
labels={'nqt':['NotQuiteThere','Local Rust stack subset']}
def register(reg):
 reg('nqt','rustqtnqt',[],[('6 7*o','42'),("'cba'r0",'abc\n'),('5RSo','15'),('65Zz 66 67 45','A-B-C\n')],'github.com/cairdcoinheringaahing/NotQuiteThere')
