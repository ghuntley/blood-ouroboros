from goteaml import line
def skate(s):
 assert '\n' not in line(s)
 return "print '"+line(s)+"'\n"
def gcode(s):
 assert '\n' not in line(s)
 return 'say "'+line(s)+'"\n'
wrap={'skate':skate,'gcodevi':gcode}
labels={'skate':['Skate','TechStudent10/Skate'],'gcodevi':['Gcode (vi3e3e3w)','vi3e3e3w/Gcode']}
def register(reg):
 for n,f,t in [('skate','s','define x "42"\nprint x'),('gcodevi','compile','x = 42\nsay x')]:
  extra = [('x = 1\nif x == 2\nsay "wrong"\nend\nif x == 1\nif x == 2\nx = 9\nend\nsay x\nend','1\n')] if n=='gcodevi' else [('fn swap(a,b)\nprint b\nprint a\nend\nswap("Alpha","Beta")','Beta\nAlpha\n')]
  reg(n,'python',['-B','/tools/goteamga/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"bc\n'),'a"bc\n')]+extra,'github.com/'+labels[n][1])
