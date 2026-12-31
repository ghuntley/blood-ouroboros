def sslmilcsu(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'printl "'+t+'";\n'
wrap={'sslmilcsu':sslmilcsu}
labels={'sslmilcsu':['Simple Scripting Language (milcsu09)','milcsu09/ssl']}
def register(reg):
 reg('sslmilcsu','cmoramsslmilcsu',[],[('printl (6*7);\n','42\n'),('a=2; printl (a+3);\n','5\n'),('printl (7-6);\n','1\n'),(sslmilcsu('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/milcsu09/ssl')
