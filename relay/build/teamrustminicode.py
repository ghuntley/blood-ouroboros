def minicode(s):
 assert s.endswith('\n')
 lines=s[:-1].split('\n')
 assert all(line and line==' '.join(line.split()) for line in lines)
 return ''.join('p '+x+'\n' for x in lines)
wrap={'minicode':minicode}
labels={'minicode':['Minicode','leonovk/minicode']}
def register(reg):
 reg('minicode','teamrustminicode',[],[('> a 36\n= a + 6\np a','42\n'),('> x alpha beta\np x','alpha beta\n'),(minicode('a"b\nc\n'),'a"b\nc\n')],'github.com/leonovk/minicode')
