import json,string,collections
D='__INSERT_TABLE__'
alphabet=string.digits+'abcdefX'
class Source(str):pass
def mapped(head,fn,tail):
 def emit(s):
  assert s.isascii() and s.count(D)==1
  source=Source(head+D.join(map(fn,s.split(D)))+tail)
  source.plain=s
  return source
 return emit
def rcode(x):return x.translate({c:'='+str(c)+'w' for c in range(128)})
def ocode(x):return x.translate({c:'ˇ'+{10:'{',9:'}'}.get(c,chr(c))+'^' for c in range(128)})
def paths():
 res={i:str(i) for i in range(10)}
 queue=collections.deque(res)
 while queue:
  i=queue.popleft()
  for k,t in [('+',i+1),('-',i-1),('*',2*i),('s',i*i),('/',i//2)]:
   if 0<=t<256 and t not in res:
    res[t]=res[i]+k;queue.append(t)
 return {i:y+'~' for i,y in res.items()}
numbers=paths()
def wcode(s):return s.translate(numbers)
rui=mapped('',rcode,'!\n')
wii=mapped('>',wcode,'.\n!\n')
oln=mapped('',ocode,'s\n')
def mms(s):
 a,b=s[:-1].split(D)
 text='$(DATA)'
 for i,c in enumerate(alphabet):text='$(SUBST '+c+','+chr(65+i)+','+text+')'
 for i,c in enumerate(alphabet):text='$(SUBST '+chr(65+i)+','+rcode(c)+','+text+')'
 return 'DATA = '+D+'\nshow :\n    @ WRITE SYS$OUTPUT "'+a+text+b+'"\n'
def par(s):
 x=s.plain
 chars=sorted(set(x.replace(D,'')+alphabet))
 vulnerable=sorted(set('0123456789+->*~s./')&set(chars))
 markers={c:'|'+'_'*(i+1)+'|' for i,c in enumerate(vulnerable)}
 assert '|' not in x and '_' not in chars
 expr=json.dumps(x)
 for a,b in list(markers.items())+[(markers.get(c,c),wcode(c)) for c in chars]:
  expr='replace('+expr+', '+json.dumps(a)+', '+json.dumps(b)+')'
 return 'module Main\nimport String (replace)\nexport main() = print(">" ++ '+expr+' ++ ".\\n!")\n'
def gql(s):
 x=s.plain
 assert not set('{}\t').intersection(x)
 return 'RETURN REGEXP_REPLACE(REPLACE('+json.dumps(x)+', "\\n", "{"), "(.)", "\\u02c7\\\\1^") || "s" AS line\n'
def flora(s):
 a,b=s.split(D)
 chars=lambda h:','.join(str(ord(c)) for c in h)
 return "msg[text->'"+D+"'].\n?- msg[text->?M], atom_codes(?A,["+chars(a)+"])@\\plg, atom_codes(?B,["+chars(b)+"])@\\plg, write(?A)@\\plg, write(?M)@\\plg, write(?B)@\\plg.\n"
wrap={'fl520':flora,'gq520':gql,'ol520':oln,'pa520':par,'wi520':wii,'mm520':mms,'ru520':rui}
def table(s,k):return {'ru520':rcode,'wi520':wcode,'ol520':ocode}.get(k,str)(s)
labels={k:[n,'Local '+desc+' / CPython WASI'] for k,n,desc in zip(wrap,['FLORA-2','GQL (Graph Query Language)','OLNMLN','par','WII2D','Module Management System','Rui'],['frame matching and Prolog calls','GQL scalar table queries and Spanner string functions','stack, variable and output machine','module expressions and String replacements','2D wrapping accumulator machine','macro and target graph evaluator','thread scheduling with ASCII output'])}
wiki='esolangs.org/w/index.php?title='
refs=['flora.sourceforge.net/docs/floraManual.pdf','cloud.google.com/spanner/docs/reference/standard-sql/graph-query-statements',wiki+'OLNMLN&oldid=106121','github.com/karthikv/par/tree/a909fc3d79a4814fc436be9fa8d00fe4d7ec36b6',wiki+'WII2D&oldid=195326','wiki.vmssoftware.com/index.php?title=Module_Management_System&oldid=2583',wiki+'Rui&oldid=79722']
tests={
 'fl520':[("p[n->6].\n?- p[n->?N], ?X is ?N*7, write(?X)@\\plg.\n",'42'),("u[a->'fox'].\nu[b->'ox'].\n?- u[b->?B], writeln(?B)@\\plg.\n",'ox\n'),("a[id->1].\nb[id->2].\nb[v->'ok'].\n?- ?P[id->2], ?P[v->?V], write(?V)@\\plg.\n",'ok')],
 'gq520':[('LET x = 6 RETURN x * 7 AS n\n','42\n'),('FOR v IN [2, 4, 7] RETURN v+1 AS x\n','3\n5\n8\n'),('RETURN UPPER("hi") || LEFT("abc", 2) AS s\n','HIab\n')],
 'ol520':[('p0006p0007*^s','42.0'),('ˇAˇBi^^s','AB'),('p0000#..&s','2.0')],
 'pa520':[('module Ex\nprod(x,y) = x * y\nexport main() = print(prod(6,7))\n','42\n'),('module S\nimport String (replace)\nexport main() = print(replace("bar","a","ee"))\n','beer\n'),('module Ex\nexport main() = print("num=" ++ to_str(11+2))\n','num=13\n')],
 'wi520':[('>8s+~.\n!\n','A'),('>9s-*//~.\n!\n','('),('>8s+~+~+~.\n!\n','ABC')],
 'mm520':[('X = banana\nall :\n  @ WRITE SYS$OUTPUT "$(SUBST a,o,$(X))"\n','bonono\n'),('A = x y z\nx :\n  @ WRITE SYS$OUTPUT "$(WORDS $(A))"\n','3\n'),('x : y\n  @ WRITE SYS$OUTPUT "B"\ny :\n  @ WRITE SYS$OUTPUT "A"\n','A\nB\n')],
 'ru520':[('=60+2.$!\n=5..w!','A'),('=3*2!\n=66w!','BBB'),('=88w=89w!','XY')]}
bad=['?- a[n->?X], write(?X)@\\plg.','RETURN z+3','^','module Test\nexport main() = print(y)','>65~.','one : two\ntwo : one\n','=aw']
def register(reg):
 for k,url in zip(wrap,refs):reg(k,'python',['-B','/tools/spr52059a/run.py',k],tests[k],url)
