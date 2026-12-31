import string,collections,json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def table(s):
 return s.translate({i:'push %d char pop '%i for i in range(128)})
class Program(str):pass
def emit(s):
 assert s.isascii()
 t=Program(D.join(table(q) for q in s.split(D))+'\n')
 t.raw=s
 return t
def whisker(t):
 chars=collections.Counter(t.raw.replace(D,''))
 digits='ABCDEFGHIJ'
 pool='KLMNOPQRSTUVWYZghijklmnopqrstuvwxyz!?:,+-=._@'
 tags={c:c for c in alpha}
 macro,pool=pool[:12],pool[12:]
 keys=iter(list(pool)+['~'+q for q in pool]+['^'+q for q in pool])
 for c,n in chars.most_common():
  if c not in tags:tags[c]=next(keys)
 token=D.join(r.translate(str.maketrans(tags)) for r in t.raw.split(D))
 changes=[]
 for key in macro:
  chunks=token.split(D)
  counts=collections.Counter()
  for chunk in chunks:
   sample=chunk[:60000]+chunk[-60000:]
   counts.update(map(''.join,zip(sample,sample[1:])))
  pair=counts.most_common(1)[0][0]
  token=D.join(chunk.replace(pair,key) for chunk in chunks)
  changes.insert(0,(key,pair))
 for x in sorted(tags,key=lambda k:(-len(tags[k]),chars[k])):
  marked='*'+str(ord(x)).translate(str.maketrans(string.digits,digits))+';'
  changes.append((tags[x],marked))
 changes.extend(zip(digits,string.digits))
 changes.extend([('*','push '),(';',' char pop ')])
 return 'print('+'replace('*len(changes)+json.dumps(token)+''.join(','+json.dumps(k)+','+json.dumps(v)+')' for k,v in changes)+')\n'
wrap={'yasbe15':emit}
prior={'whisker':whisker}
labels={'yasbe15':['YASBE','Signed stack arithmetic, reordering and output / C WASI']}
def register(reg):
 reg('yasbe15','sun56015c',[],[('push 6 push 7 mult value','42'),('push 8 copy mult push 1 add char','A'),('push 1 push 2 pushback 3 flip value pop value','31'),('push 6 push 2 div value pop pop push 7 value','3')],'esolangs.org/w/index.php?title=YASBE&oldid=159822')
