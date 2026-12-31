def emojilang(s):
 assert s.endswith('\n') and not s.endswith('\n\n') and '\r' not in s
 t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('#{','\\#{').replace('\n','\\n')
 return '💬 "'+t+'"\n'
wrap={'emojilang':emojilang}
labels={'emojilang':['Emolang (cocolato)','cocolato/emolang']}
def register(reg):
 reg('emojilang','ruby',['--disable-gems','/tools/rubyemj/main.rb'],[('💬 6 * 7\n','42\n'),('🧮 plus |x| x + 1\n💬 plus(5)\n','6\n'),(emojilang('ab"🐍\\#{foo}\n'),'ab"🐍\\#{foo}\n')],'github.com/cocolato/emolang')
