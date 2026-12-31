import re
def mauve(s):
 assert s.endswith('\n')
 parts=re.split(r'(["\\])',s[:-1])
 return 'print('+' + '.join('chr('+str(ord(x))+')' if x in ('"','\\') else '"'+x+'"' for x in parts if x)+')\n'
wrap={'mauve':mauve}
labels={'mauve':['Mauve','mauve-lang/mauve']}
def register(reg):
 reg('mauve','teamrustex',[],[('print(str(6*7))','42\n'),('print("Hi")','Hi\n'),('print("a" + chr(34) + "b")','a"b\n')],'github.com/mauve-lang/mauve')
