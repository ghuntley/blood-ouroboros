def soare(s):
 v=s.replace('\\','\\\\').replace("'", "\\'").replace('"','\\x22').replace('\n','\\n')
 return "write('"+v+"');\n"
def thusly(s):
 assert s.endswith('\n') and '"' not in s
 return '@out "'+s[:-1]+'"\n'
wrap={'soare':soare,'thusly':thusly}
labels={'soare':['SOARE','AntoineLandrieux/SOARE'],'thusly':['Thusly','elle-j/thusly']}
def register(reg):
 reg('soare','cmorrsoare',[],[('let x = 5; write(x + 3);\n','8'),('write(6 * 7);\n','42'),('write(ord("A"));\n','65'),(soare('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/AntoineLandrieux/SOARE')
 reg('thusly','cmorrthusly',[],[('var x: 5\n@out x + 3\n','8\n'),('@out 6 * 7\n','42\n'),(thusly("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/elle-j/thusly')
