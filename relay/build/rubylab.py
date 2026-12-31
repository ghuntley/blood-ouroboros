D='__INSERT_TABLE__'
class Program(str):pass
digits='0123456789'
coded='KLMNOPQRST'
lc='0123456789abcdefX'
enc={n:str(n)+'.' for n in range(128)}
def encode(s):
 assert s.isascii()
 return s.translate(enc)
def labyrinth(s):
 return Program(D.join(map(encode,s.split(D)))+'@')
def feu(s):
 assert s.count(D)==1 and isinstance(s,Program)
 def shift(v):return v.translate(str.maketrans(digits,coded))
 rules=['s/'+c+'/'+shift(encode(c))+'/g' for c in lc]+['s/'+c+'/'+n+'/g' for c,n in zip(coded,digits)]
 return '\n'.join(rules+['__DATA__',D.join(map(shift,s.split(D)))])+'\n'
wrap={'labyrinth':labyrinth}
labels={'labyrinth':['Labyrinth','m-ender/labyrinth']}
def register(reg):
 reg('labyrinth','ruby',['--disable-gems','/tools/rubylab/main.rb'],[('6_7*!@','42'),('35_7+!@','42'),(labyrinth('a"\\\n'),'a"\\\n')],'github.com/m-ender/labyrinth')
