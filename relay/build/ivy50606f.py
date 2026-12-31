D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def encode(s):return s.translate({i:'print(%d)'%i for i in range(128)})
def emit(s):
 assert s.isascii()
 return D.join(map(encode,s.split(D)))+'\n'
def bridge(s):
 l,r=s[:-1].split(D)
 def q(t):return '"'+t.replace('\\','\\\\').replace('"','\\"')+'"'
 t=q(D)
 for i,c in enumerate(alpha):t+='.replace('+q(c)+','+q(chr(i+65))+')'
 for i,c in enumerate(alpha):t+='.replace('+q(chr(i+65))+','+q(encode(c))+')'
 import collections,re,string
 keys=''.join(c for c in string.ascii_letters if c not in "print")
 best=collections.Counter(re.findall(r'print[(][0-9]+[)]',l+r)).most_common(18)
 expand=''
 for k,(phrase,n) in zip(keys,best):
  l=l.replace(phrase,k);r=r.replace(phrase,k)
  expand+='.replace('+q(k)+','+q(phrase)+')'
 return 'print(('+q(l)+'+'+t+'+'+q(r)+')'+expand+')\n' 
wrap={'todo06':emit}
labels={'todo06':['Todo','Queue of function definitions, increment and counted loops / QuickJS']}
def register(reg):
 reg('todo06','qjs',['--std','--script','/tools/ivy50606f.js'],[
 ('F(b){inc(b)print(b)}f(64)f(65)','AB'),
 ('var(a){0}loop(65){inc(a)}print(a)','A'),
 ('F(){print(88)}loop(3){f()}','XXX'),
 ('F(x){print(x)}F(33)','!')
 ],'esolangs.org/wiki/Todo')
bad=[b'print(a)',b'F(){inc(a)',b'F()f()']
