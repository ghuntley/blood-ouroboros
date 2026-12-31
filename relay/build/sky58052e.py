D='__INSERT_TABLE__'
class Code(str):pass
def shift(d):return '+'*d if d>=0 else '-'*(-d)
def block(x):
 high=x>=75;k=x-(98 if high else 52);z='~' if high else ''
 return z+shift(k)+'.'+shift(-k)+z
def encode(s):return s.translate({i:block(i) for i in range(128)})
def nilad(s):
 assert s.isascii()
 t=Code('+'*52+'~'+'+'*98+'~'+D.join(map(encode,s.split(D))))
 t.orig=s;return t
wrap={'nilad52':nilad}
labels={'nilad52':['Nilad','Two counters, jump accumulator and optional character output / CPython WASI']}
controls=[('+'*65+'.+.','AB'),('+'*65+'~'+'+'*66+'.~.','BA'),(';%--------'+'+'*65+'.','A'),(nilad('Clock 1'),'Clock 1')]
negative='?.'
def register(reg):reg('nilad52','python',['-B','/tools/sky58052e/run.py'],controls,'esolangs.org/wiki/Nilad')
