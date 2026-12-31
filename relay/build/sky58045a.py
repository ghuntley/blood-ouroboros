import collections,string
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Src(str):pass
def ringops():
 t={}
 for stem in 'DAS':
  for twice in (('2','') if stem=='S' else ('','2')):
   for side in 'RL':
    for closed in ('','C'):
     for dots in ('...','.....'):
      c='abcdefghijklmnopqrstuvwxyz0123456789.,!?+-*/%^ \n'[len(t)]
      t[ord(c)]=stem+side+twice+closed+dots
 def form(n):
  d=min(t,key=lambda j:len(t[j])+3*min(abs(j-n),256-abs(j-n)))
  i=(n-d+128)%256-128
  return t[d]+('DR.' if i>=0 else 'DR/')*abs(i)+'DRC^'
 return {i:form(i) for i in range(256)}
ring=ringops()
hexops={i:f'INC {i:02X}\nOUT\nDEC {i:02X}\n' for i in range(256)}
def ops(k):return {'ringcode45':ring,'hexs45':hexops}[k]
def table(d,k):return d.translate(ops(k))
def program(s,k):
 raw=s.encode().decode('latin1')
 v=Src(D.join(table(t,k) for t in raw.split(D))+('\n'))
 v.raw=raw
 return v
def host(p,k):
 command=ops(k)
 if k=='ringcode45':
    import compactjora
    text=p.raw.encode('latin1').decode()
    src=compactjora.output(text+'\n')[:-1]
    freq=collections.Counter(text.replace(D,''))
    for c in abc:freq[c]+=300000
    q=compactjora.literal
    def repl(a,b):return '.replace('+q(a)+','+q(b)+')'
    marks=[c for c in 'ADSRLC2./^' if c in freq]
    # Disjoint non-numeric tags. Expand these last so raw input cannot alias replacements.
    marks={c:chr(i+14) for i,c in enumerate(marks)}
    assert all(t not in text for t in marks.values())
    for c,v in marks.items():src+=repl(c,v)
    for c in sorted(freq,key=lambda x:(x in marks,freq[x],x)):
        src+=repl(marks.get(c,c),table(c.encode().decode('latin1'),k))
    return src+'\n'
 freq=collections.Counter(p.raw.replace(D,''))
 for c in abc:freq[c]+=300000
 reserved=set(''.join(command.values()))
 free=[x for x in string.ascii_letters+string.digits if x not in reserved and x not in abc and x!='q']
 available=iter(free+['q'+a+b for a in free for b in free])
 mapping={c:c if c in abc and c not in reserved else next(available) for c,_ in freq.most_common()}
 data=D.join(t.translate(str.maketrans(mapping)) for t in p.raw.split(D))
 src="'"+data+"'"
 def op(a,b):return ".replaceAll('"+a+"','"+b.replace('\n',r'\n')+"')"
 for c in abc:
    if mapping[c]!=c:src+=op(c,mapping[c])
 for c in sorted(freq,key=lambda c:(-len(mapping[c]),freq[c],c)):
    src+=op(mapping[c],command[ord(c)])
 return 'print('+src+')\n'
wrap=dict(hexs45=lambda s:program(s,'hexs45'),ringcode45=lambda s:program(s,'ringcode45'))
hosts=dict(tel=lambda p:host(p,'hexs45'),jora=lambda p:host(p,'ringcode45'))
info={
 'hexs45':('Hexssembly','Byte accumulator, hexadecimal variables, add and subtract',120850,'INC XX',[
 ('INC 48   |h|\nOUT\nINC 1D\nOUT','He'),('SEV y 26\nADD y 4\nDIS y\nSUB y 9\nDIS y','*!'),('INC 42\nOUT\nOUT\nDEC 01\nOUT','BBA')]),
 'ringcode45':('RingCode','Descriptive Tengwar notation, 2D movement, character tehtar and arithmetic',86393,'DR....',[
 ('DR...DRC^DL.....DRC^','af'),('SR2C.....DL.DLC^',':'),('AR...DR_DL...DL_DRC^DR_DRC^','qe'),('DR...DL/DRC^','`')])}
labels={k:[v[0],v[1]+' subset / WASI SDK 35'] for k,v in info.items()}
bad={k:v[3] for k,v in info.items()}
refs={k:'esolangs.org/w/index.php?oldid='+str(v[2]) for k,v in info.items()}
def register(reg):
 for k,v in info.items():reg(k,'sky58045a',[k],v[4],refs[k])
