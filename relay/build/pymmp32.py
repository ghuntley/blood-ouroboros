def silly(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return "OUTPUT '"+s[:-1].replace("'","''")+"'\n"
def muffinscript(s):
 assert s.endswith('\n') and not set(s[:-1]).intersection('"\'\n')
 return "p('"+s[:-1]+"')\n"
wrap={'muffinscript':muffinscript}
labels={'muffinscript':['MuffinScript','Justintime50/muffinscript']}
def register(reg):
 reg('muffinscript','python',['-B','/tools/pymmp32/run.py'],[('p(6 * 7)\n','42\n'),('foo = "go"\np(cat("lets ",foo))\n','lets go\n'),(muffinscript('hello\n'),'hello\n')],'github.com/Justintime50/muffinscript')
