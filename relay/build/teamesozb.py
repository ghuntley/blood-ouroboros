def kryoss(s):
 assert s.endswith('\n')
 assert s==' '.join(s.split())+'\n'
 return 'say '+s[:-1]+' $n\n'
wrap={'kryoss':kryoss}
labels={'kryoss':['Kryoss','nos1dot618/Kryoss']}
def register(reg):
 reg('kryoss','python',['-B','/tools/teamesozb/main.py'],[('say Hello everybody $n\n','Hello everybody\n'),('let value int = 42\nsay value\n','42\n'),('say Hello\n','Hello')],'github.com/nos1dot618/Kryoss/tree/eb3634f7a52fa01c49f088377e270566608158fc')
