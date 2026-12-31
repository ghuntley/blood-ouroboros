from sun56035a import D,A,stage,encode,Program
import collections,string,json
def prog(i):return ''.join('24' if i>>j&1 else '2' for j in range(8))+'27'
def pf(s):return stage(s,prog,'','F')
def name(i):return 'v'+str(i)
def play(i):return 'PLAY,::'+name(i)+"::'"
def som(s):
 assert s.post=='F'
 pre='z.z.z.STRUCTURE,primary('+''.join(prog(i)+'"::'+name(i)+"::'" for i in sorted(set(map(ord,s.raw.replace(D,'')+A))))
 post='F"::end::\'PLAY,::end::\')\'WAKEUP()\'\n'
 v=Program(pre+D.join(x.translate({i:play(i) for i in range(256)}) for x in s.raw.split(D))+post)
 v.raw=s.raw;v.pre=pre;v.post=post;return v
def packed(s,fn,avoid=''):
 raw=s.raw.split(D)
 symbols=collections.Counter(''.join(raw)+A)
 used=set(''.join(fn(ord(c)) for c in symbols)+avoid+A)
 chars=[c for c in string.ascii_letters+'!%:;,_@#^&-./~<>=?' if c not in used]
 tags=iter(chars[:-6]+[a+b for a in chars[-6:] for b in chars[:-6]])
 table={c:next(tags) for c,f in symbols.most_common()}
 parts=[x.translate(str.maketrans(table)) for x in raw]
 rules=[]
 if chr(92) in table:
  a=table[chr(92)]
  for j in range(9):
   if not any(a*4 in t for t in parts):break
   b=next(tags);parts=[x.replace(a*4,b) for x in parts];rules.insert(0,(b,a*4));a=b
 rules.extend((c,table[c]) for c in A)
 rules.extend((table[c],fn(ord(c))) for c in sorted(symbols,key=lambda c:(-len(table[c]),symbols[c])))
 return D.join(parts),rules
def liu(v):
 body,rules=packed(v,play,'QZ')
 rules.extend([('Q',v.pre),('Z',v.post[:-1])])
 q=json.dumps
 return 'let s = '+q('Q'+body+'Z')+'\n'+''.join('set s = join(split(s, '+q(k)+'), '+q(w)+')\n' for k,w in rules)+'print(s)\n'
def dyn(d,k):return encode(d,emitters[k])
emitters={'progsky35':prog,'somsky35':play}
wrap={'progsky35':pf,'somsky35':som}
labels={};register=lambda reg:None
# WhatInTheWorld: a binary decision tree, left by incrementing D, right by indirect load.
codes={};image=[]
alphabet=list(dict.fromkeys(map(ord,A+' \\()"\n;.,rtisplougmnwyhzvkq')))+[]
alphabet+=[i for i in range(256) if i not in alphabet]
def plant(ids,path):
 a=len(image);image.append(0)
 if len(ids)==1:
  image[a]=ids[0];image.append(0)
  codes[ids[0]]=path+'09120211'
 else:
  n=(1<<(3-len(path)//2)) if len(path)<8 else (len(ids)+1)//2
  # At depth four preserve a subtree for all remaining symbols.
  plant(ids[:n],path+'02')
  image[a]=len(image)
  plant(ids[n:],path+'11')
plant(alphabet,'')
def packet(s):
 return ''.join('24'+s[j:j+16]+'\n' for j in range(0,len(s),16))
def bareline(i):return packet(codes[i])
def worldline(i):return bareline(i).replace('\n','')
def world(s):
 raw=s.encode().decode('latin1')
 ids=set(map(ord,raw.replace(D,'')+A))
 # Materialize only visited branches and nonzero leaves.
 mem=[0]*len(image)
 for i in ids:
  addr=0
  for j in range(0,len(codes[i])-8,2):
   if codes[i][j:j+2]=='11':mem[addr]=image[addr];addr=mem[addr]
   else:addr+=1
  mem[addr]=i
 p=0;out=[]
 for j in reversed(range(len(mem))):
  v=mem[j]
  if j==len(mem)-1:out.append('02'*j)
  if v or j==0:out.append(('00' if v>=p else '03')*abs(v-p)+'06');p=v
  if j:out.append('05')
 pre=packet(''.join(out));post='23\n'
 v=stage(s,worldline,pre.replace('\n',''),post.strip());v.setup=pre;v.end=post;return v
def layer(v,fn,pre,post):
 ret=Program(pre+D.join(p.translate({i:fn(i) for i in range(256)}) for p in v.raw.split(D))+post)
 ret.raw=v.raw;ret.pre=pre;ret.post=post;return ret
def minimum(v):return layer(v,bareline,v.setup,v.end)
def call(i):
 j=alphabet.index(i)
 letters='ABCDEFGHIJKLMNOPQRSTUVWYZ'
 return ('K'+letters[j//25]+letters[j%25] if j>=25 else letters[j])+' '
def ix(v):
 ids=set(map(ord,v.raw.replace(D,'')+A))
 def pushes(num):return num[0]+''.join(' t '+c+' add' if c!='0' else ' t' for c in num[1:])+' print '
 words=dict.fromkeys(v.pre.split()+v.post.split())
 tags={w:'z'+str(i)+' ' for i,w in enumerate(words)}
 pre='func t ( a -- a a a a a a a a a a ) add add add add add add add add add ret '
 pre+=''.join('func '+tag+pushes(w)+'ret ' for w,tag in tags.items())
 pre+=''.join('func '+call(i)+''.join(pushes(w) for w in bareline(i).split())+'ret ' for i in sorted(ids))
 return layer(v,call,pre+''.join(tags[w] for w in v.pre.split()),''.join(tags[w] for w in v.post.split()).rstrip()+'\n')
emitters.update(ixsky35=call,baresky35=bareline,worldsky35=worldline)
wrap.update(ixsky35=ix,baresky35=minimum,worldsky35=world)
def snare(v):
 tags=dict(zip('gQWUTR'+chr(92)+'PYOhijkI','ghijklmnopqrstu'))
 # Introduce the static code after translating the dynamic table.
 def body(t):
  return t.translate({i:tags.get(chr(i),call(i)) for i in range(256)})
 l,r=map(body,v.raw.split(D))
 extra=[]
 for old,new in [('g'*64,'v'),('g'*4,'w'),('m'*32,'x')]:
  l=l.replace(old,new);r=r.replace(old,new);extra.append((new,old))
 rules=[(c,call(ord(c))) for c in A]+[('~',l),('!',r)]+extra
 rules.extend((k,call(ord(c))) for c,k in tags.items())
 rules.extend([('%',v.pre),('#',v.post)])
 q=json.dumps
 lit=q('%~'+D+'!#')
 for k,w in rules:lit='replace('+q(k)+','+q(w)+','+lit+')'
 return lit+'\n'
def frame(s):return "z.z.z.STRUCTURE,primary("+s+")'WAKEUP()'"
records={
 'somsky35':('Somnypna','Primary structure, base-36 integer variables, editing and arithmetic','som',37007,[(frame('Z"::a::\'1"::b::\'::a::+::b::"::c::\'PLAY,::c::\''),'10'),(frame('Piano"::x::\'REW,::x::\'PLAY,::x::\''),'onaiP'),(frame('word"::a::\'NEXUS,::a::"::m::\'PLAY,::m::\''),'or')],"PLAY,::x::'"),
 'progsky35':('ProgFk','Nibble stream, bit tape, skips, extended logic and ASCII output','prog',112447,[('114227F','@'),('11D1D2227F','`'),('11142E2227F','`'),('157F','')],'E'),
 'ixsky35':('Ixth','Unsigned stack, function calls, stack rearrangement and conditional execution','ix',203341,[('2 7 ( x y -- y x ) print print','2\n7\n'),('func twice ( x -- x x ) add ret 8 twice print','16\n'),('0 if 7 else 9 5 sub fi print','4\n'),('123 print','1\n')],'missing'),
 'baresky35':('BareMinimum','Prefix minimum and difference, variables, loops and numeric output','bare',108870,[('x = 3\nx{\nx\nx = -x 1\n}','321'),('+3 -9 2','3'),('z = -5 9\n-0z','4'),('002\n0051','251')],'x = +1'),
 'worldsky35':('WhatInTheWorld','Three registers, indirect memory, while loops and ASCII output','world',182120,[('00001712031823','\x02\x01'),('010107091223','\x02'),('02020811101323','\x02'),('002312','')],'17')
}
builders=wrap
wrap={}
def register_stage(reg,keys):
 for k in keys:
  n,desc,g,rev,tests,bad=records[k]
  reg(k,'python',['-B','/tools/sky58035a/'+g+'.py'],tests,'esolangs.org/w/index.php?title='+n+'&oldid='+str(rev))
