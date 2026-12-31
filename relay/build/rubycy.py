def cy(s):
 assert s.endswith('\n') and not s.endswith('\n\n')
 body=s[:-1].replace('\\',r'\\x5c').replace('"',r'\\x22').replace('#',r'\\x23').replace('\n',r'\\n')
 return '"'+body+'" print\n'
wrap={'cy':cy}
labels={'cy':['Cy','Independent Ruby interpreter (subset)']}
def register(reg):
 reg('cy','ruby',['--disable-gems','/tools/rubycy/main.rb'],[('6 7 * print','42\n'),('{ 2 * } =double 8 double print','16\n'),(cy('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/cyoce/Cy')
