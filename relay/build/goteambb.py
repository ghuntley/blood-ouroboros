from goteaml import line
from json import dumps
wrap={'loch':lambda s:'println('+dumps(line(s),ensure_ascii=False)+')\n'}
labels={'loch':['Loch','Venerons/loch']}
def register(reg):reg('loch','goteambbloch',[],[('println(6*7)','42\n'),(wrap['loch']('abc\n'),'abc\n')],'github.com/Venerons/loch')
