def tyler(s):
 assert s.endswith('\n') and '\r' not in s
 return ''.join('t '+x+'\n' for x in s[:-1].split('\n'))
wrap={'tyler':tyler}
labels={'tyler':['Tyler','TNorbury/tyler-language']}
def register(reg):
 reg('tyler','teamrustdt',[],[('y Hello\n','HELLO\n'),('t Hello\n','Hello\n'),('e greeting t hello\ngreeting\n','hello\n')],'github.com/TNorbury/tyler-language')
