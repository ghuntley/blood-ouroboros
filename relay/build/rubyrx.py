def shuwar(s):
 assert s.endswith('\n') and s[:-1].strip()==s[:-1] and '\n' not in s[:-1]
 return 'puts |'+s
wrap={'shuwar':shuwar}
labels={'shuwar':['Shuwar','dramforever/shuwar']}
def register(reg):
 reg('shuwar','ruby',['--disable-gems','/tools/rubyrx/main.rb'],[('[set x 42]\n[puts x]\n','42\n'),('[puts [begin 1 7]]\n','7\n'),(shuwar('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/dramforever/shuwar')
