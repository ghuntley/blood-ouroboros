def keylang(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'debug("'+t+'");\n'
wrap={'keylang':keylang}
labels={'keylang':['KeyLang','clicheinternetalias/keylang']}
def register(reg):
 reg('keylang','cmoragkeylang',[],[('debug(6*7);\n','42\n'),('var n = 5; debug(n+3);\n','8\n'),(keylang('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/clicheinternetalias/keylang')
