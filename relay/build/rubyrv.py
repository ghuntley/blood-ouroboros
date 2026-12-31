import json
def clojure(s):
 assert s
 q=lambda v:json.dumps(v,ensure_ascii=False)
 return '(let [head '+q(s[0])+'] (str head '+q(s[1:])+'))\n'
wrap={'clojure':clojure}
labels={'clojure':['Clojure','fedotov2d/goodheart (subset)']}
def register(reg):
 reg('clojure','ruby',['--disable-gems','/tools/rubyrv/main.rb'],[('(* 6 7)','42'),('(let [x 3] (+ x 4))','7'),(clojure('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/fedotov2d/goodheart')
