def ascode(s):
 assert '"' not in s and s.endswith('\n')
 return '"'+s+'"\n'
wrap={'ascode':ascode}
labels={'ascode':['ascode','u32i64/ascode']}
def register(reg):
 reg('ascode','ruby',['--disable-gems','/tools/rubyac/main.rb'],[('6D+','12'),('7i','8'),(ascode('a|b\\c🐍\n'),'a|b\\c🐍\n')],'github.com/u32i64/ascode')
