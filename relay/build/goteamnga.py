from goteaml import line
from json import dumps
def zod(s):
 return 'println('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'zod':zod}
labels={'zod':['Zod','theawakener0/Zod']}
def register(reg):
 reg('zod','goteamngazod',[],[('y := 6; println(y * 7)','42\n'),(zod('foo\nbar\n'),'foo\nbar\n')],'github.com/theawakener0/Zod')
