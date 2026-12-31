from goteaml import line
def dcdb(s):
 assert '"' not in s and '\n' not in line(s)
 return 'echo "'+line(s)+'"\n'
wrap={'dcdb':dcdb}
labels={'dcdb':['DCDB','codyiscoder/dcdb']}
def register(reg):
 reg('dcdb','goteamdadcdb',[],[('set n 42\nprintvar n','42\n'),(dcdb('abc\n'),'abc\n')],'github.com/codyiscoder/dcdb')
