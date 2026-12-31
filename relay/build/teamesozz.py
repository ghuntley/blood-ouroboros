def zai(s):
 assert s.endswith('\n')
 assert '"' not in s
 return 'print "'+s[:-1]+'";\n' 
wrap={'zai':zai}
labels={'zai':['Zai','sehnsucht13/zai-pl']}
def register(reg):
 reg('zai','python',['-B','/tools/teamesozz/main.py'],[('print 6 * 7;','42\n'),('print "abc" + "def";','abcdef\n'),(zai('hello\n'),'hello\n')],'github.com/sehnsucht13/zai-pl/tree/42db4195345c25d375deca80c6fb8b85fc7cd4b1')
