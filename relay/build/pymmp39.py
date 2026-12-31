def mpcode(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 words=s[:-1].split(' ')
 assert all(words) and not set(words).intersection(('b','e','p','i','s','m','w','l','if','ife','fino','use','[',']','/*','*/'))
 return 'p [ '+s[:-1]+' ]\n'
wrap={'mpcode':mpcode}
labels={'mpcode':['MPCode','weksoftware/MPCode']}
def register(reg):
 reg('mpcode','python',['-B','/tools/pymmp39/run.py'],[('p [ s [ 35 7 ] ]\n','42\n'),('=x [ 7 ] if [ l [ x > 2 ] ] [ p [ yes ] ]\n','yes\n'),(mpcode('hello world\n'),'hello world\n')],'github.com/weksoftware/MPCode')
def nurture(s):
 assert s.endswith('\n')
 slot='__INSERT_TABLE__'
 def hexfrag(part):
  return "b''.fromhex('"+part.encode().hex()+"').decode()"
 return "write("+("+'"+slot+"'+").join(hexfrag(x) for x in s[:-1].split(slot))+")\n"
