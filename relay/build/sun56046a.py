# SPDX-License-Identifier: 0BSD
import json,io
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Src(str):pass
def save(source,x):
 s=Src(source);s.x=x;return s
def tape(d):
 t=io.StringIO()
 for i,c in enumerate(d,1000000):t.write(f'0 {i} {ord(c)} {i+1} 1\n')
 t.write(f'0 {1000000+len(d)} * 500000 0\n')
 return t.getvalue()
def dl(d):return d.translate({i:f'0$+{i}\n' for i in range(128)})
def table(d,name):
 if name=='ent46':return tape(d)
 if name=='dls46':return dl(d)
 return d
def dollar(s):
 assert s.isascii()
 return save(D.join(dl(x) for x in s.split(D)),s)
def datom(s):
 # Preserve the output alphabet until all other letters have been expanded.
 x=s.x
 chars=set(x.replace(D,abc))
 protect=sorted(chars.intersection("0123456789$+\n"))
 markers=iter(chr(k) for k in range(65,127) if chr(k) not in chars)
 pairs=[(c,next(markers)) for c in protect]
 expansions=[(c,dl(c)) for c in sorted(chars-set(protect))]
 expansions+=[(marker,dl(c)) for c,marker in pairs]
 q=['[:find ?x%d . :where [(identity %s) ?x0]'%(len(pairs)+len(expansions),json.dumps(x))]
 for i,(c,t) in enumerate(pairs+expansions):
  q.append('[(clojure.string/replace ?x%d %s %s) ?x%d]'%(i,json.dumps(c),json.dumps(t),i+1))
 return ' '.join(q)+']'
def ent(s):
 a,b=s.split(D)
 assert a.startswith('«') and b.endswith('»*)')
 a,b=a[1:],b[:-3]
 assert a.isascii() and b.isascii() and 0<len(a)<499998 and 0<len(b)<499990
 prefix='256 *\n0 0 194 1 1\n0 1 171 2 1\n'
 suffix=''.join('0 %d %d %d %s\n'%(j,c,j+1,'*' if c==41 else '1') for j,c in enumerate('»*)'.encode(),500001+len(b)))
 x=prefix+''.join('0 %d %d %d 1\n'%(j,ord(c),j+1 if j<len(a)+1 else 1000000) for j,c in enumerate(a,2))
 y='* 500000 * 500001 1\n'+''.join('0 %d %d %d 1\n'%(j,ord(c),j+1) for j,c in enumerate(b,500001))+suffix
 return save(x+D+y,(a,b,prefix,suffix))
def hanc(s):
 a,b,prefix,suffix=s.x
 return ('int sig_main(char *a <a:> default '+json.dumps(a)+',char *d <d:> default "'+D+'",char *b <b:> default '+json.dumps(b)+'){int i;'
 'printf('+json.dumps(prefix)+');'
 'for(i=0;a[i];i++)printf("0 %d %d %d 1\\n",i+2,a[i],a[i+1]?i+3:1000000);'
 'for(i=0;d[i];i++)printf("0 %d %d %d 1\\n",1000000+i,d[i],1000001+i);'
 'printf("0 %d * 500000 0\\n* 500000 * 500001 1\\n",1000000+i);'
 'for(i=0;b[i];i++)printf("0 %d %d %d 1\\n",500001+i,b[i],500002+i);'
 'printf('+json.dumps(suffix)+');return 0;}')
def ups(s):
 assert '»' not in s
 return '«'+s+'»*)'
wrap=dict(upsun46=ups,hanc46=hanc,ent46=ent,datom46=datom,dls46=dollar)
labels={
 'upsun46':['User programmed','String push, numeric stack operations and ASCII / C WASI'],
 'hanc46':['Hancock','Signature switch defaults, typed locals, iteration and formatted output / C WASI'],
 'ent46':['ENTMPL','Numeric Turing machine, tape and wildcard rules / C WASI'],
 'datom46':['Datomic','Peer scalar query forms on literal relations, bindings, unification and predicates / CPython WASI'],
 'dls46':['$','Nonnegative cell assignments, copy and backwards conditional branches / C WASI']}
controls={
 'upsun46':[('«Apple»*)','Apple'),('(35)','#'),('(20(15+','25'),('hλeI','59\n')],
 'hanc46':[('int sig_main(int x <x:> default 6){printf("%d",x*7);return 0;}','42'),
           ('int sig_main(char *s <v:> default "boat"){int i;for(i=0;s[i];i++)printf("%c",s[i]+1);return 0;}','cpbu'),
           ('int sig_main(int n <n:> default 2){printf("%d",n?10-n:0);return 0;}','8')],
 'ent46':[('128 2 0 0 65 1 1 0 1 66 * *','AB'),('128 * (modulo) * 0 218 1 *','Z'),
          ('* * 0 0 70 1 0 0 1 90 2 1 70 2 67 * *','C')],
 'datom46':[('[:find ?v . :where [(ground [[1 2] [3 4]]) [[?n ?m]]] [(> ?n 2)] [(* ?m ?n) ?v]]','12'),
          ('[:find ?x . :where [(tuple 3 5) ?t] [(untuple ?t) [?x ?y]]]','3'),
          ('[:find ?z . :where [(clojure.string/replace "aabb" "a" "x") ?s] [(str ?s "!") ?z]]','xxbb!'),
          ('[:find ?x . :where [(identity 2) ?x] [(identity 4) ?x]]','')],
 'dls46':[('1$+82\n4$1\n0$4','R'),('1$+65\n2$+66\n0$1\n0$2','AB'),
          ('2$+1\n1$+0\n0$+67\n3$2\n2$1\n4$3\n+1$+4','CC')]}
bad=dict(upsun46='«unclosed',hanc46='int sig_main(char *d <s:>){return 0;}',ent46='128 1 0 0 1 0 1 0 0 2 0 0',datom46='[:find ?x . :where [(identity ?y) ?x]]',dls46='1$-1')
refs=dict(upsun46='esolangs.org/w/index.php?title=User_programmed&oldid=167627',hanc46='wcl.cs.rpi.edu/pilots/library/papers/DataStreaming/Hancock.pdf#page=26',ent46='esolangs.org/w/index.php?title=ENTMPL&oldid=73800',datom46='docs.datomic.com/query/query-data-reference.html#find-specifications',dls46='esolangs.org/w/index.php?title=%24&oldid=167965')
def register(reg):
 for k in labels:
  vm,args=('python',['-B','/tools/sun56046a.py']) if k=='datom46' else ('sun56046a',[k])
  reg(k,vm,args,controls[k],refs[k])
