def attache(s):
 assert s.endswith('\n') and not s.endswith('\n\n')
 return 'Print[`"'+s[:-1].replace('"','""')+'"]\n'
wrap={'attache':attache}
labels={'attache':['Attache','ConorOBrien-Foxx/Attache']}
def register(reg):
 reg('attache','ruby',['--disable-gems','/tools/rubyatt/main.rb'],[('Print[6*7]','42\n'),('a := 19;; Print[a+4]','23\n'),(attache('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/ConorOBrien-Foxx/Attache')
