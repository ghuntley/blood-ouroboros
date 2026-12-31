def painscript(s):
 assert s.endswith('\n')
 return ''.join('sortir_du_four("'+line+'")\n' for line in s[:-1].split('\n'))
wrap={'painscript':painscript}
labels={'painscript':['PainScript','francoisvinas13-glitch/PainScript']}
def register(reg):
 reg('painscript','python',['-B','/tools/minepain/run.py'],[('prendre a = 42\nsortir_du_four(a)\n','42\n'),('prendre x = 6\nsi x > 5 alors\nsortir_du_four("pain")\nfin\n','pain\n'),(painscript('a"b\\c\nπ\n'),'a"b\\c\nπ\n')],'github.com/francoisvinas13-glitch/PainScript/tree/8d6227a0d32b281fce2163033064337eed40e3b8')
