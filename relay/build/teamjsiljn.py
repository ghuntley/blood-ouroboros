def funcsug(s):
 assert s.endswith('\n')
 delim=next(c for c in ['`',"'","\""] if c not in s)
 return '(print '+delim+s[:-1]+delim+')\n'
wrap={'funcsug':funcsug}
labels={'funcsug':['FuncSug','cl4cnam/funcSug Lisp syntax / QuickJS']}
def register(reg):
 reg('funcsug','qjs',['--std','--script','/tools/teamjsiljn-funcsug.js'],[('(print (* 6 7))','42\n'),('(seq\n(print (+ 2 3))\n(print (- 9 2)))','5\n7\n')],'github.com/cl4cnam/funcSug/tree/aae9a035b22f74f93f3702ce6a6a0d6fcf5d3d48')
