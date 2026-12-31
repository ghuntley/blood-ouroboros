from goteaml import line
from json import dumps
def zink(s):
 return '<| '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'zink':zink}
labels={'zink':['Zink','k0dekiller/Zink']}
def register(reg):
 reg('zink','python',['-B','/tools/pymuz43/start.py'],[("<| 6 * 7\n",'42\n'),('<| "hello"\n','hello\n'),(zink('x\'y\\Z\n'),'x\'y\\Z\n')],'github.com/k0dekiller/Zink')
