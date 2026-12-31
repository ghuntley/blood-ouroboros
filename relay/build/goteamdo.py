from goteaml import line
def rista(s):
 from goteamdm import rista as original
 return original(s).replace("'","᚜+chr(39)+᚛")
def yikes(s):
 t=line(s)
 assert "'" not in t and chr(92) not in t
 return "print('"+t+"')\n"
wrap={'yikes':yikes}
labels={'yikes':['Yikes','CurtisNewbie/yikes']}
def register(reg):
 reg('yikes','goteamdoyikes',[],[('print(6*7)','42\n'),(yikes('abc\n'),'abc\n')],'github.com/CurtisNewbie/yikes')
