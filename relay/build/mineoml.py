def oml(s):
 return """'"o""".join('"'+chunk+'"s' if chunk else '' for chunk in s.split('"'))+'\n'
wrap={'oml':oml}
labels={'oml':['OML','Ordinal Manipulation Language / original Python integer stack backend']}
def register(reg):
 reg('oml','python',['-B','/tools/mineoml/run.py'],[('67*#','42'),('3(:#1-)$','321'),('5fa2ga+#','7'),('65','5\n6\n'),(oml('a"b\nZ\n'),'a"b\nZ\n')],'github.com/ConorOBrien-Foxx/OML/tree/66f6c7bc79db7d282ebbe3c9ec135b9ed4927ec9')
