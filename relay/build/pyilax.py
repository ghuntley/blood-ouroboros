def j(s):
 assert s.endswith('\n') and "'" not in s and '\n' not in s[:-1]
 return "'"+s[:1]+"','"+s[1:-1]+"'\n"
wrap={'j':j}
labels={'j':['J','ajcr/jinx with scalar and character-vector backend']}
def register(reg):
 reg('j','python',['-B','/tools/pyilax/run.py'],[('6 * 7\n','42\n'),("|. 'abc'\n",'cba\n'),("# 'test'\n",'4\n'),(j('MiX "Ed"\n'),'MiX "Ed"\n')],'github.com/ajcr/jinx/tree/3ef5b61797468f750a80ec7244d063b061a6528d')
