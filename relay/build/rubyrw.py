def uyirmei(s):
 assert s.endswith('\n') and '\r' not in s and 'UY_END' not in s
 return "எனில்(மெய்) { அச்சு <<'UY_END' }\n"+s+"UY_END\n"
wrap={'uyirmei':uyirmei}
labels={'uyirmei':['Uyirmei','rcdexta/uyirmei']}
def register(reg):
 reg('uyirmei','ruby',['--disable-gems','/tools/rubyrw/main.rb'],[('அச்சு 6 * 7\n','42\n'),('எனில்(பொய்) { அச்சு 1 }\nஇல்லைஎனில்(பொய்) { அச்சு 7 }\n','7\n'),(uyirmei('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/rcdexta/uyirmei')
