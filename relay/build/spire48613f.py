import re
def emit(s):
 assert s.isascii()
 return 'print '+', '.join('char '+str(ord(c)) if c[0] in '"\\\n\r\t' else '"'+c+'"' for c in re.findall(r'[^"\\\n\r\t]+|.',s,re.S))+'\nstop\n'
wrap={'biplan':emit}
labels={'biplan':['BIPLAN','Numeric variable, for loop and print subset / CPython WASI']}
negative=('print @missing','KeyError')
def register(reg):
 reg('biplan','python',['-B','/tools/spire48613f/main.py'],[
 ('@a = 6\nprint @a * 7','42'),
 ('for #a = 4 to 0\nprint #a\nnext','4321'),
 ('@a = 0\nfor #i = 0 to 6\n@a = @a + #i\nnext\nprint "Total ", @a','Total 15'),
 ('print char 65, char 66, char 10','AB\n')],'github.com/gioblu/BIPLAN')
