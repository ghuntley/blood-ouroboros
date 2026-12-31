from goteaml import line
def ytscript(s):
 t=line(s)
 assert t and not t.startswith(' ') and len(t.splitlines())==1
 return 'init\nsetmode runmode fullarg\noutput '+t+'\n'
wrap={'ytscript':ytscript}
labels={'ytscript':['YTScript','mclt0568/YTScript']}
def register(reg):
 reg('ytscript','python',['-B','/tools/pymuz35/start.py'],[('init\nsetvar a int 6\nsetvar b int 7\nsetvarmath c a * b\noutputvar c\n','42\n'),("init\noutput 'hello there'\n",'hello there\n'),(ytscript('x"y \\Z\n'),'x"y \\Z\n')],'github.com/mclt0568/YTScript')
