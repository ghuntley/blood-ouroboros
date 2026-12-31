"""!Мова, a typed expression and output subset."""
import json
D='__INSERT_TABLE__'
class Framed(str):pass
def mova(s):
 assert '"' not in s and '\r' not in s
 t=Framed('Пачаць main\nСкажы ("'+s.replace('\n','"+{пр}+"')+'")\nСтоп\n')
 t.body=s
 return t
def keykit(t):
 import arc49720a as key
 a,b=mova(D).split(D)
 return 'printf("%s",'+json.dumps(a)+');'+key.key(t.body).strip()+';printf("%s",'+json.dumps(b)+')\n'
wrap={'mova35':mova}
labels={'mova35':['!Мова','Typed integer declarations, expression interpolation and output subset / CPython WASI']}
controls=[('(a-Лік,9)\n(b-Лік,33)\nПачаць main\nСкажы ({a+b})\nСтоп','42'),(mova('Hello\nyou'),'Hello\nyou'),('Пачаць main\nСкажы ("N="+{8+7}+{пр})\nСтоп','N=15\n')]
negative='Пачаць main\nСкажы ({x})\nСтоп'
def register(reg):reg('mova35','python',['-B','/tools/arc49735b.py'],controls,'esolangs.org/w/index.php?title=!%D0%9C%D0%BE%D0%B2%D0%B0&oldid=152301')
