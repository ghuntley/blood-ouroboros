D='__INSERT_TABLE__'
def push(n):
 s=''
 while n:
  n,r=divmod(n,3)
  s=['00','01','11'][r]+s
  if r==2:n+=1
 return '001000'+s+'10'
def enc(c):return '111'+format(ord(c),'08b')+'00011'
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
prefix='1'+''.join(push(i)+'110'+format(i,'08b') for i in range(1,128))
class Link(str):pass
def emit(s):
 assert s.isascii() and '\0' not in s
 v=Link(prefix+D.join(map(table,s.split(D))));v.raw=s
 return v
cases=[('1'+push(6)+push(7)+'0101100010','42'),('1'+push(33)+'001010001100011','!!'),(emit('Hi!'),'Hi!'),('1100100000001'+push(1)+'100000000001'+push(9)+'00010','9')]
bad=[b'100000',b'1001001']

wrap={'binary5anz':emit}
labels={'binary5anz':['B i n a r y','Balanced ternary instructions, cells and control flow / C WASI']}
def register(reg):
 reg('binary5anz','arc53800c',[],cases,'esolangs.org/wiki/B_i_n_a_r_y')
