from json import dumps
def program(expr):return 'fn.main:<\n say('+expr+')\n enf\n>\n'
def most(s):
 assert s.endswith('\n')
 return program(dumps(s[:-1],ensure_ascii=False))
wrap={'mostlang':most}
labels={'mostlang':['Most','Vertex83/most-lang']}
def register(reg):
 reg('mostlang','teamrustmost',[],[(program('6 * 7'),'42\n'),(program('2 + 2 * 10'),'22\n'),(most('a"b\nc\n'),'a"b\nc\n')],'github.com/Vertex83/most-lang')
