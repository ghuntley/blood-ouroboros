def tigerbyte(s):
 assert s.endswith('\n') and not s[:-1].endswith('\\')
 return "print '"+s[:-1].replace("'","\\'")+"'\n"
wrap={'tigerbyte':tigerbyte}
labels={'tigerbyte':['TigerByte','bijiyiqi2017/TigerByte']}
def register(reg):
 reg('tigerbyte','python',['-B','/tools/teamesoyg/main.py'],[('x=39\nprint x+3\n','42\n'),("print 'hello'\n",'hello\n'),(tigerbyte("it's \\ok\n"),"it's \\ok\n")],'github.com/bijiyiqi2017/TigerByte/tree/57218e75c883d4b7229dfc9141c4fb81aa5917b2')
