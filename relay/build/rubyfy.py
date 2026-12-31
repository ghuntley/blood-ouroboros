def fynyl(s):
 return '"'+s.replace('"','""')+'"O\n'
wrap={'fynyl':fynyl}
labels={'fynyl':['Fynyl','Independent Ruby interpreter (subset)']}
def register(reg):
 reg('fynyl','ruby',['--disable-gems','/tools/rubyfy/main.rb'],[('6 7*o','42\n'),('3{"x"O}*','xxx'),(fynyl('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/ConorOBrien-Foxx/Fynyl')
