def encode(s):
 level=0
 for c in s:
  level+=(c=='[')-(c==']')
  assert level>=0
 assert level==0
 return '['+s+']\n'
wrap={'stxtrm':encode}
labels={'stxtrm':['STXTRM','Independent unified code/data deque / CPython WASI']}
t='a[b[c]]\n'
controls=[('[a][b].','ba'),('[xy];.','xyxy'),('[ab]:/.','ab'),('[Hello][World],','Hello'),(encode(t),t)]
def register(reg):
 reg('stxtrm','python',['-B','/tools/orbit61c/stxtrm.py'],controls,'esolangs.org/w/index.php?title=STXTRM&oldid=69909')
