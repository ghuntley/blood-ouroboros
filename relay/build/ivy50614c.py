D='__INSERT_TABLE__'
def code(c):return '0=0'+str(ord(c))+'+000\n'
def emit(s):
 assert s.isascii() and '\0' not in s
 return D.join(''.join(map(code,t)) for t in s.split(D))
controls=[('1=060+05\n0=1+01','B'),('00=02+01\n0=065+01\n0=09*08','H'),('1=03*03\n0=1*08\n0=1-01','H\b')]
negative='0001=03+04'
labels={'tmv14':['Too Many Variables!','Independent subset interpreter / CPython WASI']}
wrap={'tmv14':emit}
def register(reg):reg('tmv14','python',['-B','/tools/ivy50614c/main.py'],controls,'esolangs.org/w/index.php?title=Too_Many_Variables!&oldid=136012')
