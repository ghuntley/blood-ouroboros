import json
def fusion(s):
 return 'null | (_ => '+json.dumps(s,ensure_ascii=False)+')\n'
wrap={'fusion':fusion}
labels={'fusion':['Fusion','dunkelziffer/fusion']}
def register(reg):
 reg('fusion','ruby',['--disable-gems','/tools/rubyfsn/main.rb'],[('21 | (n => n * 2)','42'),('[3,7] | ([x,y] => y)','7'),(fusion('ab"🐍\\\n'),'ab"🐍\\\n')],'github.com/dunkelziffer/fusion')
