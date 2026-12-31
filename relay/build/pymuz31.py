from goteaml import line
from json import dumps
def zenab(s):return 'say '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'zenab':zenab}
labels={'zenab':['ZEN (Suri)','abdulakhan9132/zen-lang']}
def register(reg):
 reg('zenab','python',['-B','/tools/pymuz31/start.py'],[('fn square(n) {\n say n * n\n}\nsquare(7)\n','49\n'),('let n = 85\nsay n div 2\n','42\n'),(zenab('x"y\\Z\nA\n'),'x"y\\Z\nA\n')],'github.com/abdulakhan9132/zen-lang')
