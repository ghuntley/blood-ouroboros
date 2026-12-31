def feck(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and not s[:-1].endswith(chr(92))
 return 'puts "'+s[:-1].replace('"',chr(92)+'"')+'"\n'
wrap={'feck':feck}
labels={'feck':['Feck','burz/feck']}
def register(reg):
 reg('feck','ruby',['--disable-gems','/tools/rubyri/main.rb'],[('puts 6 * 7\n','42\n'),('a = 3\nputs a + 8\n','11\n'),(feck('a"b\n'),'a"b\n')],'github.com/burz/feck')
