import json
def kapusta(s):
 return '(.. "" '+json.dumps(s,ensure_ascii=False)+')\n'
wrap={'kapusta':kapusta}
labels={'kapusta':['Kapusta','evmorov/kapusta']}
def register(reg):
 reg('kapusta','ruby',['--disable-gems','/tools/rubyrz/main.rb'],[('(* 6 7)','42'),('(let [x 5] (+ x 2))','7'),(kapusta('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/evmorov/kapusta')
