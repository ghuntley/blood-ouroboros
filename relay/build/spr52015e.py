import ivy50648a as iv
alpha='0123456789abcdefX'
D='__INSERT_TABLE__'
chars="0123456789\n abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&'()*+,-./:;<=>?@[\\]`|~"
def literal(c):
 n=chars.index(c)
 if n<10:return c+'n'
 if n==10:return 'ac'
 return str(n//10)+'a*'+str(n%10)+'+c'
def body(s):return ''.join(map(literal,s))
def table(d):return d.translate({ord(c):body(iv.table(c,'smellivy')) for c in alpha})
class Program(str):pass
def lj(s):
 assert s.endswith('\n')
 p=Program(D.join(body(x) for x in s[:-1].split(D))+'|')
 p.payload=s
 return p
wrap={'ljapl':lj}
labels={'ljapl':['LJAPL','Queue arithmetic and indexed character output / C WASI']}
def register(reg):
 reg('ljapl','spr52015e',[],[('67*n|','42\n'),('3=+n|','6\n'),('7a*6+c|','.\n')],'esolangs.org/w/index.php?title=LJAPL&oldid=161349')
