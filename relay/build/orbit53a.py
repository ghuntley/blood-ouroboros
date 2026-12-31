def jactl(s):
 return "def msg = '''"+s.replace('\\','\\\\').replace("'","\\'")+"'''\nprint msg\n"
wrap={'jactl':jactl}
labels={'jactl':['Jactl','Original integer map, sum and text subset / CPython WASI']}
controls=[('println 10.map{ it + 1 }.sum()\n','55\n'),('def k = 3\nprintln 5.map{ it * k }.sum()\n','30\n'),("def s = 'hi'\nprint s + s\n",'hihi'),(jactl("abc'''\\d\nq"),"abc'''\\d\nq")]
def register(reg):
 reg('jactl','python',['-B','/tools/orbit53a.py'],controls,'github.com/jaccomoc/jactl')
