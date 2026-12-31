def wtfinterp(s):
 return 'print("'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'");\n'
wrap={'wtfinterp':wtfinterp}
labels={'wtfinterp':['Wtf','a1exwang/wtf-interp']}
def register(reg):
 reg('wtfinterp','ruby',['--disable-gems','/tools/rubywtf/main.rb'],[('print(6*7);','42'),('a = 11;print(a+5);','16'),(wtfinterp('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/a1exwang/wtf-interp')
