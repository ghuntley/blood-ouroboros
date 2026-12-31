from goteaml import line
def grua(s):
 assert '//' not in s and not line(s).endswith('/')
 return 'x = //'+line(s)+'//\n'
wrap={'grua':grua}
labels={'grua':['GRUA','devgithub-sl/grua']}
def register(reg):
 reg('grua','goteamergrua',[],[('x = 6\ny = x * 7','42\n'),(grua('abc\n'),'abc\n')],'github.com/devgithub-sl/grua')
