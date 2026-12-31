def crow(s):
 assert s.endswith('\n') and '\r' not in s
 return "log['"+s[:-1].replace('\\','\\\\').replace("'","\\'").replace(chr(96),'\\'+chr(96)).replace('\n','\\n').replace('\t','\\t')+"']\n"
def cubescript(s):
 assert s.endswith('\n') and '\r' not in s
 return 'echo "'+s[:-1].replace('^','^^').replace('"','^"').replace('\n','^n').replace('\t','^t')+'"\n'
wrap={'crow':crow,'cubescript':cubescript}
labels={'crow':['Crow','Crow log and expression subset / CPython WASI'],'cubescript':['Cubescript','Cube 2 command subset / CPython WASI']}
controls={
 'crow':[('x = 7\nlog[x * 6]\n','42\n'),("s = 'aaaa'\nlog[len[s] + 8]\nlog[str[len[s]]]\n",'12\n4\n'),(crow("it's \\a\n\x60hello\x60\n"),"it's \\a\n\x60hello\x60\n")],
 'cubescript':[('x = 6\necho (* $x 7)\n','42\n'),('alias name cube\necho $name (+ (strlen $name) 2)\n','cube 6\n'),(cubescript('a"^n\nb\n'),'a"^n\nb\n')]}
def register(reg):
 for n,ref in [('crow','github.com/agncrow/crow'),('cubescript','rosettacode.org/wiki/Category:Cubescript')]:
  reg(n,'python',['-B','/tools/orbit42a/'+n+'.py'],controls[n],ref)
