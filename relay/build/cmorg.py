def senegal(s):
 assert s.endswith('\n')
 return 'println("'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'");\n'
def szl(s):
 assert s.endswith('\n')
 return '$echo {'+s[:-1]+'}\n'
wrap={'szl':szl,'senegal':senegal}
labels={'szl':['szl','dimkr/szl'],'senegal':['Senegal','SenegalLang/Senegal']}
def register(reg):
 reg('szl','cmorgszl',[],[('$* 6 7\n','42\n'),('$+ [$* 3 5] 2\n','17\n'),(szl('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/dimkr/szl')
 reg('senegal','cmorgsenegal',[],[('function sq(x) {return x*x;} println(sq(8));\n','64\n'),('var x=7; println(x*6);\n','42\n'),(senegal('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/SenegalLang/Senegal')
