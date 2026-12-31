import collections,string,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def beet(i):return ''.join('>/' if c=='1' else '><>/' for c in format(i,'08b'))+'|'
def num(i):return ''.join('434' if i>>j&1 else '4' for j in range(8))+'6'
def encode(s,fn):
 t=s.encode().decode('latin1')
 return t.translate({ord(c):fn(ord(c)) for c in set(t)})
def stage(s,fn,pre='',post=''):
 v=Program(pre+D.join(encode(p,fn) for p in s.split(D))+post)
 v.raw=s.encode().decode('latin1');v.pre=pre;v.post=post;v.fn=fn
 return v
from collections import Counter
def dasel(v):
 # Keep repeated pieces in the simultaneous substitution dictionary.
 raw=v.raw.split(D)
 phrases={}
 for n in [24,16,8,4]:
  common=Counter(t[i:i+n] for t in raw for i in range(0,len(t)-n+1,n))
  for phrase,freq in common.most_common(12):
   if freq<300 or max(map(ord,phrase))>=256:continue
   if sum(t.count(phrase) for t in raw)<300:continue
   alias=chr(256+len(phrases))
   phrases[alias]=phrase
   raw=[t.replace(phrase,alias) for t in raw]
 avail=[c for c in string.ascii_letters+string.digits+'_~@#!%:;,.-=+?' if c not in A]
 table={c:c for c in A}
 tags=iter(avail[:-5]+[p+c for p in avail[-5:] for c in avail[:-5]])
 for c,f in Counter(''.join(raw)).most_common():
  if c not in table:table[c]=next(tags)
 text=D.join(x.translate(str.maketrans(table)) for x in raw)
 return "replace('"+text+"'"+''.join(",'"+k+"','"+''.join(beet(ord(x)) for x in phrases.get(c,c))+"'" for c,k in table.items())+")\n"
def pack(v,avoid=''):
 s=v.raw
 fn=v.fn
 symbols=collections.Counter(s.replace(D,'')+A)
 used=set(''.join(fn(ord(c)) for c in symbols)+avoid)
 avail=[c for c in string.ascii_letters+'#%&:;!?()~_-' if c not in A and c not in used]
 tags=iter(avail[:-5]+[prefix+c for prefix in avail[-5:] for c in avail[:-5]])
 table={c:next(tags) for c,n in symbols.most_common()}
 chunks=[x.translate(str.maketrans(table)) for x in s.split(D)]
 rules=[]
 if chr(92) in table:
  slash=table[chr(92)]
  for i in range(1,11):
   if not any(slash*4 in x for x in chunks):break
   new=next(tags)
   chunks=[x.replace(slash*4,new) for x in chunks]
   rules.insert(0,(new,slash*4));slash=new
 rules.extend((c,table[c]) for c in A)
 rules.extend((table[c],fn(ord(c))) for c in sorted(symbols,key=lambda c:(-len(table[c]),symbols[c])))
 return D.join(chunks),rules
def bhojpuri(v):
 body,rules=pack(v,'Z');rules.append(('Z','0'))
 q=json.dumps
 x='jagah('*len(rules)+q(body+'Z')+''.join(','+q(a)+','+q(b)+')' for a,b in rules)
 return 'ka ho bhaiya\nbol ho '+x+';\nchalat bani bhaiya\n'
builders={'beetsun35':lambda s:stage(s,beet),'numsun35':lambda s:stage(s,num,'','0\n')}
def dim(i):return '=%02X.'%i
def stages(body,rules,tiny=False):
 q=(lambda s:"'"+s+"'") if tiny else json.dumps
 code='';e=q(body)
 for i in range(0,len(rules),22):
  block=rules[i:i+22]
  e='replace('*len(block)+e+''.join(','+q(k)+','+q(v)+')' for k,v in block)
  if i+22<len(rules):
   name='v'+str(i)
   code+='let '+name+' = '+e+('; ' if tiny else ' ')
   e=name
 return code+'print('+e+')\n'
def rillfujo(v):
 return stages(*pack(v))
def search():
 paths={0:''}
 for _ in range(36):
  for n,c in tuple(paths.items()):
   for i,t in [(n-1,'1'),((n+1)**2-1,'+-'),*((k*(n+1)-1,'++%v'+'1'*(5-k)+'-') for k in range(2,6)),*((k,'v'+'1'*(4-k)) for k in range(1,5) if not n)]:
    if 0<=i<=150 and (i not in paths or len(c+t)<len(paths[i])):paths[i]=c+t
 return paths
paths=search()
def ap(i):
 assert i>0
 return paths[i]+'+/|-%'
def arn(v):
 body,rules=pack(v)
 x='"'+body+'"'
 return x+''.join(' :! "'+a+'" :| "'+b+'"' for a,b in rules)+'\n'
def numeral(i):return '?f,?x,'+'.f,'*i+'x,'
def ename(i):return 'B'+'ghijklmnopqr'[i//12]+'ghijklmnopqr'[i%12]+','
def el(i):return '..K,'+ename(i)
def church(s):
 ids=sorted(set(map(ord,s+A)))
 pre='#'+'.'*len(ids)+''.join('?'+ename(i) for i in ids)+'?K,?N,'
 post='N,'+''.join(numeral(i) for i in ids)+'\n'
 return stage(s,el,pre,post)
def tinyhaji(v):
 # A final LF is supplied by print.
 body,rules=pack(v,'YZ')
 rules.extend([('Y',v.pre),('Z',v.post[:-1])])
 return stages('Y'+body+'Z',rules,True)
builders.update(dimsun35=lambda s:stage(s,dim,'','\n'),apsun35=lambda s:stage(s,ap),efsun35=church)
emitters=dict(dimsun35=dim,apsun35=ap,efsun35=el,beetsun35=beet,numsun35=num)
def dyn(d,k):return encode(d,emitters[k])
records={
 'beetsun35':('Beetle','Two-dimensional ant tape, loops and output queue','beet',156896,[('>///|','\x07'),('><{^/|}','\x01'),(']>/|','\x00'),('>/{>/}|','\x03')],'{'),
 'numsun35':('Number2D','Toroidal program grid and bit tape','num',140092,[('334334333433433434444444460','H'),('34510\n   4\n   3\n   0',''),('34460','@'),('343460','\x00')],'90'),
 'apsun35':('Apysi','Single-row stack arithmetic, rotations and output','ap',171026,[('v+/@','4'),('v1+/@','3'),('v+-+/@@','4'),('v+-111++%v11-+/|-%','A')],'v|'),
 'dimsun35':('Dimensional','Sparse multidimensional byte space, coordinate and value loops','dim',188987,[('=40+.','A'),('>4>4?4.','\x02'),('=03[.-]','\x03\x02\x01'),(':H.:i.','Hi')],'['),
 'efsun35':('Evalsfuck','Prefix lambda calculus with Church numerals and Church lists','ef',198025,[('@?f,?x,.f,.f,x,','2'),('#?K,?N,..K,'+numeral(65)+'N,','A'),('@.?x,x,'+numeral(4),'4'),('#?a,?b,b,','')],'@?x,')
}
names={k:(n,desc+' / CPython WASI') for k,(n,desc,*_) in records.items()}
def register_stage(reg,keys):
 for k,(n,desc,g,rev,tests,bad) in records.items():
  if k in keys:reg(k,'python',['-B','/tools/sun56035a/'+g+'.py'],tests,'esolangs.org/w/index.php?title='+n+'&oldid='+str(rev))

wrap={}
labels={}
def register(reg):pass
def meeting(s):
 from pulse60b import frame
 assert s.isascii() and s.endswith('\n')
 # Only use chat hex escapes for double quotes. Later stages quote both slash and quote.
 return frame("std'out@println(\""+s[:-1].translate({n:'\\x%04x'%n for n in [*range(32),34,92,127]})+'").')
