def luacat(s):
 assert s.endswith('\n') and '"' not in s
 return ': main "'+s[:-1]+'" print ;\n'
wrap={'luacat':luacat}
labels={'luacat':['lua_cat','Verdex/lua_cat']}
def register(reg):
 reg('luacat','lua',['/tools/teamluar/luacat.lua'],[(': main 6 36 + print ;','42\n'),(': main 5 dup + print ;','10\n'),(luacat('abc\n'),'abc\n')],'github.com/Verdex/lua_cat')
