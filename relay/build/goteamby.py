from goteaml import line
def peepo(s):
 assert '"' not in s and '\n' not in line(s)
 return 'peepoChat "'+line(s)+'".\n'
wrap={'peepo':peepo}
labels={'peepo':['peepoScript','ohnishant/peepoScript']}
def register(reg):
 reg('peepo','goteambypeepo',[],[('PepoG x 6. peepoChat mitosis x 7.','42\n'),(peepo('abc\n'),'abc\n')],'github.com/ohnishant/peepoScript')
