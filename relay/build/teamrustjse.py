import json
def jse_expr(s):
 assert s.endswith('\n')
 item=s[:-1]
 if item.startswith('$'):item='$'+item
 return json.dumps(['$get',{'program':item},'program'],ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'jse_expr':jse_expr}
labels={'jse_expr':['JSE (JSON Structural Expression)','jse 0.2.4']}
def register(reg):
 reg('jse_expr','teamrustjse',[],[('["$and",true,["$not",false]]','true\n'),('["$head",["$tail",[11,42,82]]]','42\n'),('["$get",{"fruit":"pear"},"fruit"]','pear\n')],'github.com/MarchLiu/jse')
