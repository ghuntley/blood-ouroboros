def umu(s):
 return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t')+'"\n'
wrap={'umu':umu}
labels={'umu':['Umu','takomachan/umu']}
def register(reg):
 reg('umu','ruby',['--disable-gems','/tools/rubyumu/main.rb'],[('6.* 7','42'),('if 1.< 2 then 7 else 9','7'),(umu('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/takomachan/umu')
