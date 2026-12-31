import re
def art(s):
 assert s.endswith('\n')
 t=re.sub(r'[\x00-\x1f"\\]',lambda m:'\\%03d'%ord(m[0]),s[:-1])
 return 'class Relay {func emit(x){print(x);}} new Relay().emit("'+t+'");\n'
wrap={'luappart':art}
labels={'luappart':['Lua++ (artofcoding212)','artofcoding212/LuaPlusPlus']}
def register(reg):
 reg('luappart','lua',['/tools/teamluav/luappart.lua'],[('class Math {func Add(x,y){return x+y;}} print(new Math().Add(2,2));','4\n'),('var x = 6; print(x * 7);','42\n'),('func sum(x, y){return x + y;} print(sum(4,5));','9\n'),(art('a"b\'c\n'),'a"b\'c\n')],'github.com/artofcoding212/LuaPlusPlus')
