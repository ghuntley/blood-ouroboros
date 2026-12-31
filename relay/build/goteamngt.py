from json import dumps
from goteaml import line
def glisp(s):return '(println '+dumps(line(s),ensure_ascii=False)+')\n'
def golisp(s):return '(write-string '+dumps(s,ensure_ascii=False)+')\n'
wrap={'glisp':glisp,'golisp':golisp}
labels={'glisp':['GLisp','zhemao/glisp'],'golisp':['GoLisp','SteelSeries/golisp']}
def register(reg):
 for n,t in [('glisp','(defn twice [x] (* x 2)) (println (twice 21))'),('golisp','(define x 6) (if (eq? (* x 7) 42) (write-string "yes\\n") (write-string "no"))')]:
  reg(n,'goteamngt'+n,[],[(t+'\n','42\n' if n=='glisp' else 'yes\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+labels[n][1])
