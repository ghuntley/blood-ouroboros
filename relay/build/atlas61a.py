def encode(s):
 assert s.endswith('\n')
 return '(println "'+s[:-1].translate({ord(c):'\\x%02x'%ord(c) for c in '"\\\n\r\t$'})+'")\n'
wrap={'phel':encode}
labels={'phel':['Phel','Independent Phel functional subset / CPython WASI']}
s='abc"\\\n$7\n'
controls=[('(defn square [x] (* x x)) (println (reduce + (map square [2 3 4])))','29\n'),('(println (let [x 10 y (+ x 2)] (* y 3)))','36\n'),('(println (str (php/strtoupper "hi") (php/strlen "π")))','HI2\n'),(encode(s),s)]
def register(reg):
 reg('phel','python',['-B','/tools/atlas61a/phel.py'],controls,'github.com/phel-lang/phel-lang/tree/e33eb62558328b691e699cd2157a7a92a09310f0')
