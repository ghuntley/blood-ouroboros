def mynah(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('$','\\$')
 return 'let program = "'+t+'"\nprint(program)\n'
wrap={'mynah':mynah}
labels={'mynah':['Mynah','sogwon/mynah']}
def register(reg):
 reg('mynah','cmorvmynah',[],[('print(len([1,2,3]))\n','3\n'),('print(6 * 7)\n','42\n'),(mynah('a"b\nc\\d$foo\n'),'a"b\nc\\d$foo\n')],'github.com/sogwon/mynah')
