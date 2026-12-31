def lenti2(s):
 assert s.endswith('\n')
 lines=s[:-1].split('\n')
 assert all(x==x.rstrip() for x in lines)
 return ''.join('printF:'+line+'\n' for line in lines)
wrap={'lenti2':lenti2}
labels={'lenti2':['Lenti2','akrtkk/lenti2']}
def register(reg):
 reg('lenti2','python',['-B','/tools/pyils/run.py'],[('a = 6\nb = a * 7\nprintF[b]\n','42\n'),(lenti2('a"b\nc\n'),'a"b\nc\n')],'github.com/akrtkk/lenti2')
