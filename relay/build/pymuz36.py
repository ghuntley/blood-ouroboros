from goteaml import line
from json import dumps
def zyph(s):return 'show '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'zyph':zyph}
labels={'zyph':['Zyph','Muralikrishnapopuri/zyph']}
def register(reg):
 reg('zyph','python',['-B','/tools/pymuz36/start.py'],[('set n 6\nshow n * 7\n','42\n'),('repeat 2 as i\n show "ok"\nend\n','ok\nok\n'),(zyph('x"y\\Z\nA\n'),'x"y\\Z\nA\n')],'github.com/Muralikrishnapopuri/zyph')
