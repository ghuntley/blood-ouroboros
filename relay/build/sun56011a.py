import json,string
from collections import Counter
from functools import partial,lru_cache
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
icfp=string.ascii_letters+string.digits+''.join(c for c in string.punctuation if c not in '{}')+' \n'
assert len(icfp)==94
encode=str.maketrans(icfp,''.join(map(chr,range(33,127))))
def calc(i):
 return '*0'+''.join('*2'+('*+' if b=='1' else '') for b in bin(i)[2:])[2:]+'*p'
def binary(i):
 d=i-57;run='?'*abs(d)
 return ('!' if d<0 else '')+run+'.!'+run+('!' if d>=0 else '')
@lru_cache(None)
def star(i):
 if i<10:return str(i)
 options=[star(i//2)+'C+'+('1+' if i%2 else '')]
 options.extend(star(i-n)+str(n)+'+' for n in range(1,10))
 return min(options,key=len)
@lru_cache(None)
def word(k,i):
 if k=='crupe11':return str(i)+' '
 if k=='sstar11':return star(i)+'_'
 if k=='calc11':return calc(i)
 if k=='icfp11':return calc(i).translate(encode)
 if k=='b1n11':return binary(i)
 raise KeyError(k)
def table(d,k):
 return d.translate({ord(c):word(k,ord(c)) for c in set(d)})
class Link(str):pass
plans=[('limx','b1n11','til'),('kwe','sstar11','hank'),('clad','crupe11','emberjs'),('emberjs','icfp11 calc11','refgc')]
head={'b1n11':'0'+'?'*55,'crupe11':'','sstar11':'','calc11':'','icfp11':'B. S'}
tail={'b1n11':'\n','crupe11':',±\n','sstar11':'\n','calc11':'','icfp11':'\n'}
def delta(n):
 return ('!' if n<0 else '')+'?'*abs(n)+('!' if n<0 else '')+'.'
def bcode(s):
 # Keep the current control value in the counter between adjacent static bytes.
 # The table segment begins and ends at 57.
 a,b=s.split(D)
 def diffs(t):
  p=57
  for c in t:
   yield chr(128+ord(c)-p)
   p=ord(c)
 pre=''.join(diffs(a))
 post=''.join(diffs(b))
 reset=delta(57-ord(a[-1]))[:-1]
 codes={i:delta(i-128) for i in range(1,256)}
 p=Link(head['b1n11']+pre.translate(codes)+reset+D+post.translate(codes)+'\n')
 p.left=pre;p.right=post;p.reset=reset
 return p
def source(k,s):
 if k=='b1n11':return bcode(s)
 if k=='icfp11':s=s.raw
 if k=='sstar11':s=s.encode('utf-8').decode('latin1')
 if k not in ('sstar11','calc11') and k!='icfp11':assert s.isascii()
 front=head[k]
 if k=='crupe11':
  assert D not in s[:2]
  front=table(s[:2],k)+'(0,1)O ';s=s[2:]
 if k=='icfp11':
  assert D not in s[:1]
  front+=table(s[:1],k)+' S';s=s[1:]
 p=Link(front+D.join(table(x,k) for x in s.split(D))+tail[k])
 p.raw=s;p.front=front
 return p
def tokens(k,p):
 freq=Counter(p.raw.replace(D,''))
 for x in alpha:freq[x]+=130000
 used=set(''.join(word(k,ord(x)) for x in freq))
 # Delay digits until every input token has expanded.
 mask={str(i):chr(103+i) for i in range(10) if str(i) in used}
 if k=='b1n11':mask={}
 spare=''.join(x for x in string.ascii_letters if x not in set(alpha+('ZYQ' if k=='crupe11' else 'ZY'))|used|set(mask.values()))
 tags={x:x for x in alpha}
 labels=iter(list(spare)+['Z'+i for i in spare]+['Y'+i for i in spare]+['ZZ'+i for i in spare]+['YY'+i for i in spare]+['ZY'+i+j for i in spare for j in spare])
 for x,_ in freq.most_common():
  if x not in tags:tags[x]=next(labels)
 text=D.join(x.translate(str.maketrans(tags)) for x in p.raw.split(D))
 steps=[(tags[x],word(k,ord(x)).translate(str.maketrans(mask))) for x in sorted(freq,key=lambda x:(-len(tags[x]),freq[x]))]
 steps.extend((v,x) for x,v in mask.items())
 return text,steps
def shorten(text):
 rules=[]
 marks=iter(string.ascii_letters)
 for k in (64,24,12,8,6,4):
  freq=Counter(text[j:j+k] for j in range(0,len(text)-k,59))
  for t,count in freq.most_common(18):
   if count<12 or len(rules)>=52:break
   if not t.isalpha() or text.count(t)*(k-3)<5800:continue
   key='@'+next(marks)+'_'
   text=text.replace(t,key)
   rules.append((key,t))
 return text,list(reversed(rules))
def limx(p):
 counts=Counter(p.left+p.right)
 alphabet=string.ascii_letters
 letters=[c for c in alphabet if c not in alpha+'YZ']
 labels=iter(letters+['Z'+a for a in letters]+['Y'+a for a in letters]+['ZZ'+a+b for a in letters for b in letters])
 tags={x:next(labels) for x,_ in counts.most_common()}
 words=[(tags[t],delta(ord(t)-128)) for t in sorted(tags,key=lambda t:(-len(tags[t]),counts[t]))]
 # Restore the boundary independently of the dynamic alphabet.
 words+=[('@',p.reset)]+sorted([(c,binary(ord(c))) for c in alpha],key=lambda t:len(t[1]))
 text=p.left.translate(str.maketrans(tags))+'@'+D+p.right.translate(str.maketrans(tags))
 text,expand=shorten(text)
 words=expand+words
 return 'let x = "'+text+'";'+''.join('x = regex.replace(x,"/'+a+'/g","'+b+'") ' for a,b in words)+'println(strcon("'+head['b1n11']+'",x))\n'
def emit(h,k,p):
 if h=='limx':return limx(p)
 text,steps=tokens(k,p)
 if h=='kwe':
  return 'webata { dochieEriri } site na "kwechiri:eriri"\nbipụta('+'dochieEriri('*len(steps)+'"'+text+'"'+''.join(',"'+x+'","'+y+'")' for x,y in steps)+')\n'
 q=lambda s:json.dumps(s,ensure_ascii=False)
 script=('let ' if h=='emberjs' else '')+'v = '+q(text)+'\n'+''.join('v = replace(v,'+q(x)+','+q(y)+')\n' for x,y in steps)
 if h=='clad':script=script.replace(',',' ')
 return script+('print(' if h=='emberjs' else 'say(')+q(p.front)+' + v + '+q(tail[k][:-1])+')\n'
wrap={k:partial(source,k) for k in head}
hosts={h:partial(emit,h,ks.split()[0]) for h,ks,t in plans}
def wiki(name,rev):return 'esolangs.org/w/index.php?title='+name+'&oldid='+str(rev)
specs={
'crupe11':('Crupe','Top-range grouping, focus, reverse, negate, collapse and ASCII output',wiki('Crupe',171150),[('65 66 (0,1)±','BA'),('30 37 (0,1)#(0,0)±','C'),('72 105 (0,1)O 33 ,±','Hi!')],'1 (0,2)±'),
'icfp11':('ICFP','Contest 2024 expression evaluator, lexical closures and string results','icfpcontest2024.github.io/icfp.html',[('SB%,,/}Q/2,$_','Hello World!'),('BT B+ I" I# S4%34','tes'),('B$ L! B. v! v! S!','aa'),('? B> I# I$ S9%3 S./','no')],'B. S!'),
'calc11':('Calculator fuck','Two-register command pairs with floor division and character output',wiki('Calculator_fuck',132588),[('*+'+'*2'*6+'*+*p','A'),('+*'+'2*'*5+'**'+'*2*+*+*p','B'),('*+'+'*2'*7+'*g*+*+*+*p','C')],'*d'),
'sstar11':('(*)','Three bounded stacks, duplication, arithmetic and byte output',wiki('(*)',166387),[('8C+C+C+1+_','A'),('99+9+9+9+9+9+3+_','B'),('9´8C+C+C+3+_´´$','C')],'123456'),
'b1n11':('B1nary','Counters, preference state, reversal and Unicode output',wiki('B1nary',108755),[('0'*36+'.','H'),('0'*32+'?.??.!?.','ACB'),('1'*30+'1?/.','@')],'[')}
specs['calc11'][3].append(('*+'*4+'+*'*13+'*m*p*-*-*p','42'))
specs['sstar11'][3].append(('6C+C+C+4+C_2^+_','42'))
specs['b1n11'][3].append(('!0!.','Ā'))
specs['crupe11'][3].append(('80 79 (0,1)O = ±','PO'))
specs['icfp11'][3].append(('U$ U# S4%34','test'))
labels={k:[n,t+(' / CPython WASI' if k=='icfp11' else ' / WASI SDK 35')] for k,(n,t,*_) in specs.items()}
def register(reg):
 for k,(_,_,ref,tests,bad) in specs.items():
  if k=='icfp11':reg(k,'python',['-B','/tools/sun56011a/main.py',k],tests,ref)
  else:reg(k,'sun56011a',[k],tests,ref)
