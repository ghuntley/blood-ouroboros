import mineix,minefour
D='__INSERT_TABLE__'
prefix='stage n as int; operation {print(3.6);'
suffix='println(4);}\n'
statements={ord(str(n)):'print('+str(n)+');' for n in range(10)}
def expand(table):
 return minefour.encode(table).translate(statements)
class Source(str):pass
def ripple(s):
 assert s.startswith('3.6') and s.endswith('4\n') and s.count(D)==1
 middle=s[3:-2]
 assert middle.replace(D,'').isdigit()
 src=Source(prefix+D.join(x.translate(statements) for x in middle.split(D))+suffix)
 src.middle=middle
 return src
def ixqus(s):
 if not isinstance(s,Source):return mineix.ixqus(s)
 def define(name,text):
  return 'Ι'+name+''.join(mineix.letter(ord(c)) for c in text)+'Θ'
 defs=define('Π',prefix)+define('Λ',suffix)
 return defs+''.join(define(chr(n),v) for n,v in statements.items())+'Π'+s.middle+'Λ\n'
wrap={'ripple':ripple,'ixqus':ixqus}
labels={'ripple':['Ripple','Independent numeric simulation subset / CPython WASI']}
examples=[
 ('stage n as long; init {n<0> = 2;} operation {n<next> = n<now> * 7; println(n<next>);}','14\n'),
 ('stage x as int; init { var total as int = 0; for(i=1 to 6) { total = total + i; } x<0> = total; } operation {print(x<now> * 2);}','42'),
 ('stage x as float; init { x<0> = sqrt(81.0); } operation { println(x<now> / 2.0); }','4.5\n'),
 ('stage n as int; operation {print(3.6);print(0);print(4);println(5);}','3.6045\n')]
def register(reg):
 reg('ripple','python',['-B','/tools/cometP3/run.py'],examples,'github.com/Ripple-Lang/Ripple/tree/e553b54883b1b02f978bb559565fdccea0fa5c24')
