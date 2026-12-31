from goteaml import line
def gray(s):
 assert ')' not in line(s)[:-1] and '\n' not in line(s) and line(s)[0].isalpha()
 return 'print '+line(s)+'\n'
def rex(s):
 from goteamge import rex as original
 return original(s)[:-2].replace(')',chr(92)+'u0029')+')\n'
wrap={'graylang':gray}
labels={'graylang':['Gray','oliver-jt/gray-programming-language']}
def register(reg):
 reg('graylang','python',['-B','/tools/goteamgf/g.py'],[('print (6*7)','42\n'),('print ["hello" "!"]','hello!\n')],'github.com/oliver-jt/gray-programming-language')
