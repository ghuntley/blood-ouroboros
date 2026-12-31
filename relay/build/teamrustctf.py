D='__INSERT_TABLE__'
bits={i:f'{i:08b}'[::-1] for i in range(128)}
def encode(s):
 assert s.isascii()
 return s.translate(bits)
def ctfuck(s):
 return D.join(encode(part) for part in s.split(D))+'\n.$[2|2]\n'
def sed_ctf(s):
 assert s.endswith('\n.$[2|2]\n')
 tag=str.maketrans('01','oi')
 p='s@^@'+s.split('\n')[0].translate(tag)+'@'
 for c in '0123456789abcdefX':
  p+=';s@'+c+'@'+encode(c).translate(tag)+'@g'
 return p+';y@oi@01@;p;x;s@^@.$[2|2]@\n'
wrap={'ctfuck':ctfuck}
labels={'ctfuck':['CTFuck','pro465/ctfuck']}
def register(reg):
 reg('ctfuck','teamrustctf',[],[('10000010\n.$[2|2]','A'),('01:$.','\x01'),('11110000\n.$[2|2]','\x0f')],'github.com/pro465/ctfuck')
