def echoccode(s):
 assert s.endswith('\n')
 return ''.join('print '+line+'\n' for line in s[:-1].split('\n'))+'exit\n'
wrap={'echoccode':echoccode}
labels={'echoccode':['echo-lang','Ccode-archives/echo-lang']}
def register(reg):
 reg('echoccode','python',['-B','/tools/teamesozi/lang.py','-c'],[('test:=hello world\nprint test$\nexit\n','hello world\n'),('a:=6\nb:=7\nprint a$ and b$\nexit\n','6 and 7\n'),(echoccode('Hello\nworld\n'),'Hello\nworld\n')],'github.com/Ccode-archives/echo-lang/tree/35b4bd544a28d0d60124a978e8e533e91e416877')
