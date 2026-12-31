import json
D='__INSERT_TABLE__'
def emit(s):
 assert s.endswith('\n')
 return '(defobject payload := '+json.dumps(s[:-1])+') (defobject result := (if (= (* 3 2) 6) payload ""))'
wrap={'kifivy':emit}
labels={'kifivy':['Knowledge Interchange Format','Ground object definitions and conditional terms subset / QuickJS']}
def register(reg):
 reg('kifivy','qjs',['--std','--script','/tools/ivy50648e.js'],controls,'www.jfsowa.com/ikl/KIFdpans.htm')
controls=[('(defobject result := (+ 2 (* 5 8)))', '42\n'), ('(defobject result := (if (> 1 2) "bad" "ok"))', 'ok\n'), ('(defobject three := 3) (defobject result := (* three three))', '9\n')]
negative='(defobject result := missing)'
