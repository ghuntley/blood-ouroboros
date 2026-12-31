from goteaml import line
def yamspl(s):
 t=line(s)
 assert '\r' not in t
 return "print '"+t.replace(chr(92),chr(92)*2).replace(chr(39),chr(92)+chr(39)).replace('\n',r'\n').replace('\t',r'\t')+"'\n"
wrap={'yamspl':yamspl}
labels={'yamspl':['YAMSPL','Gudhein3/yamspl']}
def register(reg):
 reg('yamspl','python',['-B','/tools/pymuz41/start.py'],[("let abc = (a b)\nshow abc\n",'(a b)\n'),("print 'hello'\n",'hello\n'),(yamspl('x\'y\\Z\nA\n'),'x\'y\\Z\nA\n')],'github.com/Gudhein3/yamspl')
