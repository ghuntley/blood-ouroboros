def encode(s):
 return '&["'+s.replace('"]','""]$&["]')+'"]$\n'
wrap={'ampell':encode}
labels={'ampell':['Ampell','Named stacks and functions / CPython WASI']}
negative='&[1]?[x]'
tests=[('&[Hello, world!]$','Hello, world!'),('&[3]&[7]@sum[+$%]<[sum:]$','107'),('&[5]>>n\\[b]&[n]&[2]*$\\[main]$','105'),(encode('a"]b\n'),'a"]b\n')]
def register(reg):
 reg('ampell','python',['-B','/tools/comet50a/ampell.py'],tests,'esolangs.org/w/index.php?title=Ampell&oldid=160616')
