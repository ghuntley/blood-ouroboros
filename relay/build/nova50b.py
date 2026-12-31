def mythlang(s):
 assert s.endswith('\n')
 return 'message(str) := '+ascii(s[:-1]).replace('[','\\x5b').replace(']','\\x5d')+';\noutput message;\n'
wrap={'mythlang':mythlang}
labels={'mythlang':['MythLang','Original typed variable and loop subset / CPython WASI']}
negative='n(num) := "not a number"; output n;'
def register(reg):
 reg('mythlang','python',['-B','/tools/nova50b/mythlang.py'],[('n(num) := 3; while n > 0 { output n^2; n := n - 1; }','9\n4\n1\n'),('v(num) := 4 ^^ 1; if v = 5 { output "yes"; } else { output "no"; }','yes\n'),(mythlang('a"b\\c\nx\n'),'a"b\\c\nx\n')],'esolangs.org/w/index.php?title=MythLang&oldid=158459')
