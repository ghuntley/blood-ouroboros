def mips(s):
 assert '\0' not in s
 return '.data\nmsg: .asciiz "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')+'"\n.text\nmain:\nla $a0, msg\nli $v0, 4\nsyscall\nli $v0, 10\nsyscall\n'
wrap={'mips':mips}
labels={'mips':['MIPS','kumavale/mipsi (MIPS-32 assembly)']}
def register(reg):
 reg('mips','teamrustmips',[],[('.text\nmain:\nli $t0, 6\nli $t1, 7\nmul $a0, $t0, $t1\nli $v0, 1\nsyscall\n','42'),('.text\nmain:\nli $a0, 60\naddi $a0, $a0, 5\nli $v0, 11\nsyscall\n','A'),(mips('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/kumavale/mipsi')
