def tidy(s):
 return 'write("'+s.replace('"','""')+'")\n'
wrap={'tidy':tidy}
labels={'tidy':['Tidy','Independent Ruby interpreter (finite ranges subset)']}
def register(reg):
 reg('tidy','ruby',['--disable-gems','/tools/rubytd/main.rb'],[('write(sum([1,4]))','10'),('x := 10; write(count([2,x[))','8'),(tidy('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/ConorOBrien-Foxx/Tidy')
