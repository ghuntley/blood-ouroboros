def enc(s):
 # Substitute runs in each half without touching the table delimiter.
 marker='__INSERT_TABLE__'
 assert s.count(marker)==1
 rules=[]
 for token,word in [('!', 'Q'*64),('^',chr(92)*128),('&','Z5C'*16)]:
  assert token not in s
  if word in s:
   s=s.replace(word,token)
   rules.append((token,word))
 out='('+s+')'
 for token,word in reversed(rules):
  out='d('+token+')'+out+'('+word+')'
 return out+'\n'
wrap={'savage19':enc}
labels={'savage19':['Savage Operator','Prefix operator, substitution and literal applicative subset / CPython WASI']}
controls=[("b'(A)(B)",'BA'),('d(a)(banana)(u)','bununu'),('[(K)(x!)(x)]K(hey)','hey!'),("a'i(foo)w(bar)",'foobar')]
reject="a'(unclosed"
def register(reg):reg('savage19','python',['-B','/tools/spr52019c/main.py'],controls,'esolangs.org/w/index.php?title=Savage_Operator&oldid=147467')
