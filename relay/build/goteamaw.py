from json import dumps
from goteaml import line
def jpl(s):
 return "println('"+dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'u0022').replace("'",chr(92)+'u0027')+"') \n"
def kai(s):
 assert '"' not in s and s.endswith(' \n')
 return 'print("'+s[:-2]+'");\n'
wrap={'kairo':kai}
labels={'kairo':['Kairo','AntarMukhopadhyaya/Kairo']}
def register(reg):reg('kairo','goteamawkairo',[],[('print(6*7);','42 \n'),(kai('abc \n'),'abc \n')],'github.com/AntarMukhopadhyaya/Kairo')
