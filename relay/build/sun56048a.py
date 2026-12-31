D='__INSERT_TABLE__'
class Vector(str):pass
def enc(s):return ' '.join(map(str,map(ord,s)))
def emit(s):
 assert '}' not in s
 a,b=s.split(D)
 result=Vector('<'+enc(a)+' '+D+' '+enc(b)+' 0>,4/0')
 result.raw=s
 return result
def producer(v):
 return ',o{<},O{'+v.raw+'}o{ 0>,4/0}'
wrap={'fracplus48':emit}
labels={'fracplus48':['Fractran++','Prime-exponent execution and output formats / CPython WASI']}
tests=[('8,3/2,1/0','27'),('65,3/0','A'),('<79 75 0>,4/0','OK'),('4,5/2,1/0,3/0','25\x19')]
negative='5,1/0,0/1'
def register(reg):
 reg('fracplus48','python',['-B','/tools/sun56048a.py'],tests,'esolangs.org/w/index.php?title=Fractran%2B%2B&oldid=55292')
