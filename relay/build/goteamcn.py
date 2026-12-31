from goteaml import line
from json import dumps
def lycka(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'lycka':lycka}
labels={'lycka':['Lycka','TAICHI1129/Lycka']}
def register(reg):
 reg('lycka','goteamcnlycka',[],[('set("n") to(35) print(n+7)','42\n'),(lycka('abc\n'),'abc\n')],'github.com/TAICHI1129/Lycka')
