def logoslang(s):
 assert s.endswith('\n') and '\r' not in s
 return 'Editor\n'+'write newline\n'.join('write "'+line+'"\n' for line in s[:-1].split('\n'))+'copy\nminimise\nEmail\npaste\nsend\n'
wrap={'logoslang':logoslang}
labels={'logoslang':['logOS','IFcoltransG/logOS-lang']}
def register(reg):
 reg('logoslang','python',['-B','/tools/pyilak/run.py'],[('Calculator 6\n* 7\ncopy\nminimise\nEmail\npaste\nsend\n','42\n'),(logoslang('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/IFcoltransG/logOS-lang')
