import sun56022a as a, nova25a, json
D=a.D
def birch(s):
 return a.emit(s,a.tree,a.forest(s),'\n')
def halon(s):
 if not hasattr(s,'o'):return nova25a.halon(s)
 tokens=dict(zip('芽右出根','wxzy'))
 def shorten(s):return s.translate(str.maketrans(tokens))
 v,pairs=a.replace(s.o,lambda c:shorten(a.tree(c)),'wxzy#~')
 def lit(t):
  assert '"' not in t and '$' not in t
  return '"'+t+'"'
 def rep(x,y):return '$v=str_replace('+lit(x)+','+lit(y)+',$v);'
 rules=' '.join(k+'|'+t for k,t in pairs)
 src='$v='+lit(v)+';$r=str_split('+lit(rules)+'," ");$i=0;while($i<'+str(len(pairs))+'){$p=str_split($r[$i],"|");$v=str_replace($p[0],$p[1],$v);$i+=1;}'
 src+='$v=str_replace("0","++++++++++",'+lit(shorten(a.forest(s.o)).replace('++++++++++','0'))+').$v;'
 for char,token in tokens.items():
  src+=rep(token,''.join('\\x%02x'%b for b in char.encode()))
 return src+'echo $v;\n'
wrap={'birch560':birch}
labels={'birch560':['樺木','Ordered tree, loops, pruning and Unicode output / WASI SDK 35']}
tests=[('++++++++「芽++++++++根-」芽+出','A'),('芽++右++++左出右出','\x02\x04'),('芽++右+++左剥芽出','\x03')]
bad={'birch560':'++「'}
def table(d,k):return a.table(d,k)
def register(reg):
 def ext(k,v,args,t,r):
  if k=='halon':reg(k,v,['-B','/tools/sun56022b/halon.py'],t+[('echo str_replace("a","XY","aba");','XYbXY\n')],r)
 nova25a.register(ext)
 reg('birch560','sun56022a',['birch560'],tests,'esolangs.org/wiki/%E6%A8%BA%E6%9C%A8')
