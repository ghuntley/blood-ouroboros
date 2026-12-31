import json
def apricot(s):
 assert s.endswith('\n')
 return '(println '+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'apricot':apricot}
labels={'apricot':['Apricot','Apricot functional subset on QuickJS']}
def register(reg):
 reg('apricot','qjs',['--std','--script','/tools/comet48a.js'],[
 ('(defn square [x] (* x x)) (println (+ (square 6) 6))','42\n'),
 ('(println (if (< 2 4) "yes" "no"))','yes\n'),
 ('(defn diff [x y] (- x y)) (println (diff 8 3))','5\n')],'rubydoc.info/gems/apricot/file/README.md')
negative='(println missing)'
