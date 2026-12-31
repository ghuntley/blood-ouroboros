def xel(s):
 assert s and s[0].isalnum()
 return "='"+s[0]+"' + '"+s[1:].replace("'","\\'")+"'\n"
wrap={'xel':xel}
labels={'xel':['Xel','jmettraux/xel.rb']}
def register(reg):
 reg('xel','ruby',['--disable-gems','/tools/rubyro/main.rb'],[('=6*7','42'),('=1+2*3<9','true'),(xel("a'\\b🐍\n"),"a'\\b🐍\n")],'github.com/jmettraux/xel.rb')
