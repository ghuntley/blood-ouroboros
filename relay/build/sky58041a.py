import json
from collections import Counter
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class Source(str):pass
def table(s,n):
 if n!='yac58041':return s
 return s.translate({ord(c):':.'+'#'*(i+1) for i,c in enumerate(alpha)})
def yac(s):
 assert s.isascii()
 symbols=alpha+''.join(sorted(set(s.replace(D,''))-set(alpha)))
 init=''.join('{.'+'#'*(i+1)+','+'#'*ord(c) for i,c in enumerate(symbols))
 codes=['']*128
 for i,c in enumerate(symbols):codes[ord(c)]=':.'+'#'*(i+1)
 t=Source(init+D.join(part.translate(dict(enumerate(codes))) for part in s.split(D)))
 t.orig=s;t.init=init;t.codes=codes
 return t
def proc(name,action):return "(process "+name+" (procedure '"+action+"))\n"
def job(action):return proc("emit",action)+"(workflow relay (processes (list (list emit))))\n"
def gwl(s):
 codes=['']*128
 # Letters label complete print commands or runs of variable-name marks.
 rename={}
 for c in alpha:
  rename[ord(c)]=c;codes[ord(c)]=s.codes[ord(c)]
 spare=''.join(c for c in 'ghijklmnoprstuvwxyz' if c not in alpha)
 codes[ord('g')]=':.'
 for i,k in enumerate(spare[1:8]):codes[ord(k)]='#'*(1<<i)
 extra=[c for c,n in Counter(s.orig.replace(D,'')).most_common() if c not in alpha]
 for i,c in enumerate(extra):
  operation=s.codes[ord(c)]
  if i<4:
   key=spare[8+i];rename[ord(c)]=key;codes[ord(key)]=operation
  else:
   marks=len(operation)-2
   assert 0<marks<128
   rename[ord(c)]='g'+''.join(k for i,k in enumerate(spare[1:8]) if marks>>i&1)
 pieces=[a.translate(rename) for a in s.orig.split(D)]
 for key in spare[12:]:
  pair,count=Counter(zip(''.join(pieces),''.join(pieces)[1:])).most_common(1)[0]
  if count<700:break
  codes[ord(key)]=''.join(codes[ord(c)] for c in pair)
  pieces=[a.replace(''.join(pair),key) for a in pieces]
 vec='#('+' '.join(map(json.dumps,codes))+')' 
 return job('(begin (display '+json.dumps(s.init)+') (string-for-each (lambda (c) (display (vector-ref '+vec+' (char->integer c)))) '+json.dumps(D.join(pieces))+'))')
wrap={'gwl58041':gwl,'yac58041':yac}
def install(w):pass
labels={'gwl58041':['Guix Workflow Language','GWL dependency scheduler and Scheme procedures / CPython WASI'],'yac58041':['.yacuabll','Prefix operations and numbered variables / CPython WASI']}
controls={'gwl58041':[(job('(display (* 6 7))'),'42'),(proc('b','(display "B")')+proc('a','(display "A")')+'(workflow test (processes (list (list b a))))','AB'),(job('(string-for-each (lambda (v) (display (+ 1 (char->integer v)))) "AB")'),'6667')],
'yac58041':[('{.#,###b.#,####@.#','12'),('@<,##,###','5'),('{.#,########b.#,########}.#,#:.#','A')]}
bad={'gwl58041':proc('a','(display 7)')+'(workflow test (processes (list (list a a))))','yac58041':':.##'}
refs={'gwl58041':'guixwl.org/manual/gwl.pdf#page=8','yac58041':'esolangs.org/w/index.php?title=.yacuabll&oldid=195155'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/sky58041a/lang.py',k],controls[k],refs[k])
