import re
def fop(s):
 return '{/^/='+re.sub(r'[\\{}*$ ]',lambda m:'\\'+m[0],s)+'}\n'
wrap={'fop':fop}
labels={'fop':['Fop','jhollinger/fop-lang-rb']}
def register(reg):
 reg('fop','ruby',['--disable-gems','/tools/rubyfop/main.rb'],[('{/^/+42}','42'),('{/.*/-8}{/^/>foo}','-8foo'),(fop('a"b \\{}*$1🐍\n'),'a"b \\{}*$1🐍\n')],'github.com/jhollinger/fop-lang-rb')
