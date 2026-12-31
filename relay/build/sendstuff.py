from teamrustx import Generated
from goteamd import clean
def ref(c):return '>'+str(ord(c))
def header(s):
 return '|o(Output)'+''.join('|%d(Add %d >o)'%(n,n) for n in sorted(set(map(ord,s+'0123456789abcdefX'))))
def send(s):
 return Generated(s,ref,header(s))
def expr(s):
 text=s.target
 m='{'+','.join(clean(c)+":'"+ref(c)+"'" for c in sorted(set(text+'0123456789abcdefX')))+'}'
 return 'let d='+m+';'+clean(header(text))+'+join(map(split('+clean(text)+",''),{d[#]}),'')"
wrap=dict(sendstuff=send,expr=expr)
labels={'sendstuff':['SendStuff','bangyen/esolangs']}
def register(reg):
 reg('sendstuff','python',['-B','/tools/esohost/main.py','sendstuff'],[('>(Add 6 >(Multiply 7 >(OutputNumber)))','42'),('|o(Output)|a(Add 65 >o)|b(Add 66 >o)>a>b>a','ABA')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/sendstuff')
