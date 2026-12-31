def quoted(s):
 assert s.endswith('\n')
 return s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
def sparkle(s):
 return '(print "'+quoted(s).replace('$','$$')+'")\n'
def seascript(s):
 return 'print("'+quoted(s)+'");\n'
wrap={'sparkle':sparkle,'seascript':seascript}
labels={'sparkle':['Sparkle (rlwq)','rlwq/Sparkle'],'seascript':['SeaScript','viown/SeaScript']}
def register(reg):
 reg('sparkle','cmorqsparkle',[],[('(let f (lambda (x) (+ x 3))) (print "$0" (f 5))\n','8\n'),('(print "$0" (* 6 7))\n','42\n'),(sparkle('a"b\nc\\d$\n'),'a"b\nc\\d$\n')],'github.com/rlwq/Sparkle')
 reg('seascript','cmorqseascript',[],[('decl x = 5; print(x+3);\n','8\n'),('print(6*7);\n','42\n'),(seascript('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/viown/SeaScript')
