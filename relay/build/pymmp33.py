def mchain(s):
 assert s.endswith('\n') and not set(s[:-1]).intersection("=;\t\r\n'") and '//' not in s
 return "_='"+s[:-1]+"'~println()\n"
wrap={'mchain':mchain}
labels={'mchain':['mchain','michirakara/mchain']}
def register(reg):
 reg('mchain','python',['-B','/tools/pymmp33/run.py'],[('x=6~mult(7)~println();\n','42\n'),("x='5'~parseInt()~add(6);_=x~println();\n","11\n"),(mchain('hello\n'),'hello\n')],'github.com/michirakara/mchain')
