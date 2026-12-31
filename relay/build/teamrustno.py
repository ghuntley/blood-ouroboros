from json import dumps
def constant(s):
 assert s.endswith('\n') and '"' not in s
 return '"'+s[:-1]+'" print\n'
wrap={'constant_jb':constant}
labels={'constant_jb':['Constant','JadonBelair/Constant']}
def register(reg):
 reg('constant_jb','teamrustno',[],[('6 bind x x 7 * print','42\n'),('"a" "b" + print','ab\n'),('proc hi do "Hi" print end call hi','Hi\n'),('2 dup + print','4\n')],'github.com/jadonbelair/constant')
def cookie(s):
 assert s.endswith('\n')
 text=dumps(s[:-1],ensure_ascii=True)[1:-1].replace('\\"',r'\u0022').replace('`',r'\u0060').replace('$',r'\u0024')
 return "sprinkle(`"+text+"`);\n"
def consult(s):
 assert s.endswith('\n')
 return 'kick off\nsocialise '+dumps(s[:-1]).replace(chr(96),r'\u0060')+'\nclose the loop\n'
