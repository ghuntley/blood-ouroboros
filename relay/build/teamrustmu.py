from json import dumps
def josie(s):
 return '["util.concat",'+dumps(s,ensure_ascii=False)+']\n'
wrap={'josie':josie}
labels={'josie':['JOSIE','josie-lang/josie-rs']}
def register(reg):
 reg('josie',"teamrustmu",[],[('["+",40,2]', '42.0'), ('["util.concat","Hi"]', 'Hi'), ('["util.concat","a\\nb"]', 'a\nb')],'github.com/josie-lang/josie-rs')
