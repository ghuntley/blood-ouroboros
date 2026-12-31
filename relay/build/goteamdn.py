from json import dumps
from goteaml import line
def chidoli(s):return 'fn main() { print('+dumps(line(s),ensure_ascii=False)+') }\n'
wrap={'chidoli':chidoli}
labels={'chidoli':['Chidoli','tkakkie/chidoli']}
def register(reg):
 reg('chidoli','goteamdnchidoli',[],[('fn main() { print(6*7) }','42\n'),(chidoli('abc\n'),'abc\n')],'github.com/tkakkie/chidoli')
