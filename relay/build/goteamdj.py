from json import dumps
from goteaml import line
def bisayawa(s):return 'sulat('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'bisayawa':bisayawa}
labels={'bisayawa':['Bisayawa','iorkdevvvv/Bisayawa-']}
def register(reg):
 reg('bisayawa','goteamdjbisayawa',[],[('butang n = 6\nsulat(n * 7)','42\n'),(bisayawa('abc\n'),'abc\n')],'github.com/iorkdevvvv/Bisayawa-')
