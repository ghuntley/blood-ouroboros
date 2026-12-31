from goteaml import line
from json import dumps
def wfox(s):
 t=line(s)
 assert '\r' not in t
 return "Put 'x'="+dumps(t,ensure_ascii=False)+", print ['x'];\n"
wrap={'wfox':wfox}
labels={'wfox':['W-Fox','Maria68xa/W-Fox']}
def register(reg):
 reg('wfox','python',['-B','/tools/pymuz38/start.py'],[("Put 'x'=6 ^ 7, print ['x'];\n",'42.0\n'),("Put 'y'=\"hi\" & \"!\", print ['y'];\n",'hi!\n'),(wfox('x"y\\Z\nA\n'),'x"y\\Z\nA\n')],'github.com/Maria68xa/W-Fox')
