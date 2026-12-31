def burrito(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'println('+""" + "'" + """.join("'"+t+"'" for t in s[:-1].split("'"))+')\n'
wrap={'burrito':burrito}
labels={'burrito':['Burrito','burritolang/burrito']}
def register(reg):
 reg('burrito','python',['-B','/tools/pyad21/run.py'],[('x = 6\nprintln(x * 7)\n','42\n'),('println(5 - 2)\n','3\n'),(burrito('a"b\'c\n'),'a"b\'c\n')],'github.com/burritolang/burrito')
