import string,collections,json
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Source(str):pass
spec={'semo04':('SeMo-PATH','Self-modifying program grid, memory and orthogonal execution',147273),'my04':('Foobar and Foobaz and Barbaz, oh my!','Bitwise assignment, output and program counter',156269),'fat04':('Psychairefatback (Archive)','Bit plane, comparison, jumps and subroutines',113367)}
labels={k:[v[0],v[1]+' subset / CPython WASI'] for k,v in spec.items()}
def register(reg):
 for k,v in spec.items():reg(k,'python',['-B','/tools/sky58004a.py',k],tests[k],'esolangs.org/w/index.php?oldid='+str(v[2]))
# A subroutine starts at each fixed line and returns to the original pointer.
def fatbank():
 rows=['jmp 0'];lookup={}
 for i in range(128):
  lookup[i]=len(rows)+1
  for b in f'{i:08b}':
   rows.extend(['set' if b=='1' else 'clr','mov right'])
  rows.extend(['mov left']*8+['otc','ret'])
 rows[0]='jmp '+str(len(rows)+1)
 return '\n'.join(rows)+'\n',lookup
bank,addresses=fatbank()
def semov(n):
 return 'V'*n+'A'*(-n)
def inc(n):
 return '+'*n+'-'*(-n)
slots=list(map(ord,'456789abcdef0123X'))+[10,32,92,116,47,73,120]
def code(k,c):
 n=ord(c)
 if k=='semo04':
  j=min(range(len(slots)),key=lambda j:abs(n-slots[j])+j)
  x=slots[j]
  return semov(j)+inc(n-x)+'.'+inc(x-n)+semov(-j)+' '
 if k=='my04':return f'{n} and {n} and 0, oh my.\n'
 if k=='fat04':return f'jsb {addresses[n]}\n'
def dyn(d,k):
 return d.translate({ord(c):code(k,c) for c in set(d)})
def init(k):
 if k=='semo04':return '$V'+'V'.join(inc(i) for i in slots)+'A'*(len(slots)-1)+' '
 if k=='fat04':return bank
 return ''
def make(k):
 def f(s):
  raw=s
  assert raw.isascii(),k
  end={'semo04':'#\n','fat04':'end\n'}.get(k,'')
  t=Source(init(k)+D.join(dyn(v,k) for v in raw.split(D))+end)
  t.raw=raw;t.key=k;t.end=end
  return t
 return f
def js(t):
 k=t.key;s=t.raw
 hist=collections.Counter(s.replace(D,''))
 tags={c:c for c in ABC}
 occupied=''.join(code(k,c) for c in set(s+ABC))
 free=[c for c in string.ascii_letters+';:<>-=/' if c not in ABC+occupied+'JQVZx']
 pool=iter(free+[p+c for p in '_@%' for c in free])
 for c,_ in hist.most_common():
  if c not in tags:tags[c]=next(pool)
 body=D.join(p.translate(str.maketrans(tags)) for p in s.split(D))
 pairs=[]
 for c in ABC:
  if c in occupied:tags[c]=next(pool);pairs.append((c,tags[c]))
 pairs+=[(tags[c],code(k,c)) for c in sorted(tags,key=lambda x:(-len(tags[x]),hist[x]*len(code(k,x))))]
 if init(k):body='!'+body;pairs.append(('!',init(k)))
 if t.end[:-1]:body+='~';pairs.append(('~',t.end[:-1]))
 elif not t.end:
  # The print command supplies the final LF. Use a separate final tag.
  c=s[-1];assert body.endswith(tags[c])
  body=body[:-len(tags[c])]+'~';pairs.append(('~',code(k,c)[:-1]))
 q=json.dumps;x=q(body)
 op='words.replace' if k=='fat04' else 'replace'
 for a,b in pairs:x=op+'('+x+','+q(a)+','+q(b)+')'
 return {'semo04':'say ','my04':'ipakita ','fat04':'bring "words"\nsay '}[k]+x+'\n'
wrap={k:make(k) for k in spec}
hosts={'parithi':js,'diwa':js,'omlang':js}
tests={
 'semo04':[('$+.#','%'),('$\\\n .\n #','$'),('$V+++.#','\x03'),('$V+!+..#','\x01\x01'),('$V+}++.{.#','\x02\x01')],
 'my04':[('65 and 255 and 0, oh my.','A'),('64 and 64 and 0, oh my!\n! and 64 and 0, oh my.\n1 and 1 and 255, oh my.','@A'),('2 and 2 and 0, oh my...\n1 and 1 and 0, oh my.\n66 and 67 and 0, oh my.','B')],
 'fat04':[('set\nmov right\nset\nmov left\noti\nend','49152'),('jsb 4\notc\nend\nmov right\nset\nmov left\nret','@'),('set\ncmp right\nbgt 5\nclr\noti\nend','32768')],
}
bad={'semo04':'$V+','my04':'1 and 42','fat04':'ret'}

