from goteaml import line
from json import dumps
wrap={'octave':lambda s:'disp('+dumps(line(s),ensure_ascii=False)+');\n'}
labels={'octave':['GNU Octave','gdey/goctave']}
def register(reg):
 reg('octave','goteamamoctave',[],[('disp([6 7](1) * 7);','42\n'),(wrap['octave']('abc\n'),'abc\n')],'github.com/gdey/goctave')
