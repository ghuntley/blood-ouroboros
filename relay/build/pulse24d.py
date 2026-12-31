def encode(s):
 assert s.endswith(' \n') and '{' not in s and '\r' not in s
 lines=s[:-1].split('\n')
 assert all(x.endswith(' ') and not x.endswith('  ') for x in lines)
 return ''.join("linux "+line[:-1]+"\n" for line in lines)
wrap={'linuxlang':encode}
labels={'linuxlang':['LinuxLang','Variable, arithmetic, branch and loop subset / CPython WASI']}
def register(reg):
 reg('linuxlang','python',['-B','/tools/pulse24d.py'],[("li a 8\nli b 7\nnux a > 3\nlinux {a+b}\nx","15\n"),("li msg abc\nlili 2 > 0\nlinux {msg}\nx","abc \nabc \n"),("linux Hello, world!","Hello, world! \n")],'github.com/ORBCHADM1/LinuxLang')
