def strlang(s):
 return '`'+s.replace('`','``')+'`o;\n'
wrap={'strlang':strlang}
labels={'strlang':['str','Independent Ruby interpreter (preamble subset)']}
def register(reg):
 reg('strlang','ruby',['--disable-gems','/tools/rubystr/main.rb'],[('6 7*o;','42'),('8d+o;','16'),(strlang('hi`🐍\\\n'),'hi`🐍\\\n')],'github.com/ConorOBrien-Foxx/str')
