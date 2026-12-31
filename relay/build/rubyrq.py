def keisan(s):
 return '"" + "'+s.replace('\\','\\\\').replace('"','\\"').replace('\r','\\r').replace('\n','\\n')+'"\n'
wrap={'keisan':keisan}
labels={'keisan':['Keisan','project-eutopia/keisan']}
def register(reg):
 reg('keisan','ruby',['--disable-gems','/tools/rubyrq/main.rb'],[('6 * 7','42'),('x = 3\nx**2 + 2','11'),(keisan('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/project-eutopia/keisan')
