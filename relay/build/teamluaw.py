import re
def mini(s):
 assert s
 args=[str(ord(x)) if len(x)==1 and x in '"\\ \n\r\t' else '"'+x+'"' for x in re.split('(["\\\\ \\n\\r\\t])',s) if x]
 return ' ! '+' '.join(args)+'\n'
def jan(s):
 assert s.startswith(' ') and s.endswith('\n') and '\n' not in s[:-1] and '  ' not in s and not s.endswith(' \n')
 return 'PRINT'+s+'HALT\n'
wrap={'janpl':jan,'minirip':mini}
labels={'janpl':['JAN','jpedryc/jan-language'],'minirip':['mini-rip','tixonochekAscended/mini-rip']}
def register(reg):
 for n,a,b,c in [
 ('janpl',('PUSH 3\nPUSH 3\nSUB\nJUMP.EQ.0 ok\nPRINT no\nok:\nPRINT yes\nHALT\n',' yes\n'),('PRINT one\nPRINT two\nHALT\n',' one\n two\n'),' abc\n'),
 ('minirip',('$ x 6\n+ x 36\n# x\n','42'),('@ msg "hello"\n! msg\n','hello'),'a "b"\\c\n')]:
  reg(n,'lua',['/tools/teamluaw/'+n+'.lua'],[a,b,(wrap[n](c),c)],'github.com/'+labels[n][1])
