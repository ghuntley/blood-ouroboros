def dentaku(s):
 assert "/*" not in s
 parts=['"'+piece+'"' for piece in s.split('"')]
 return 'CONCAT('+(", '" + chr(34) + "', ").join(parts)+', "")\n'
wrap={'dentaku':dentaku}
labels={'dentaku':['Dentaku','rubysolo/dentaku']}
def register(reg):
 reg('dentaku','ruby',['--disable-gems','/tools/rubyru/main.rb'],[('6 * 7','42'),('IF(2>1, "yes", "no")','yes'),(dentaku('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/rubysolo/dentaku')
