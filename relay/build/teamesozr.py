def lalalang(s):
 assert s.endswith('\n')
 assert '"' not in s[:-1]
 return 'let x = "'+s[:-1]+'"; x;\n' 
wrap={'lalalang':lalalang}
labels={'lalalang':['La La Lang','manoloesparta/lalalang']}
def register(reg):
 reg('lalalang','python',['-B','/tools/teamesozr/main.py'],[('6 * 7;','42\n'),('let x = 39; x + 3;','42\n'),(lalalang('Hi\n'),'Hi\n')],'github.com/manoloesparta/lalalang/tree/9ef167f690ac866b9625fca40ba9b267f8affbba')
