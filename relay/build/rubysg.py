def shinygem(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and not any(c in s for c in ('\r','\t','::s::','\v','\f')) and s.startswith('derive output = ')
 return 'log> '+s[:-1].replace(' ','::s::')+'\n'
wrap={'shinygem':shinygem}
labels={'shinygem':['ShinyGem','Creation6969/ShinyGem']}
def register(reg):
 reg('shinygem','ruby',['--disable-gems','/tools/rubysg/main.rb'],[('sevens rep seven six log<','sixs\n'),('x = 42 var x log<','42\n'),(shinygem('derive output = "hi 🐍"\n'),'derive output = "hi 🐍"\n')],'github.com/Creation6969/ShinyGem')
