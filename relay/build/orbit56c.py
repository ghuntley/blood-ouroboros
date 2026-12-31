import json
def rainbo(s):
    return '(def payload (prepare '+json.dumps(s,ensure_ascii=False)+'))\n;{(defn prepare (s) s)}\n{(printf "~a" payload)}\n'
wrap={'rainbo':rainbo}
labels={'rainbo':['Rainbo','Compile-only and runtime binding contexts / Python WASI']}
def register(reg):
    reg('rainbo','python',['-B','/tools/orbit56c/run.py'],[
      ('(def ten (add 5 5)) ;{(defn (add x y) (+ x y))} {(defn (add x y) (- x y)) (printf "~a ~a~n" ten (add 9 2))}','10 7\n'),
      ('(defn fib (n) (if (<= n 1) n (+ (fib (- n 1)) (fib (- n 2))))) {(printf "~a" (fib 9))}','34'),
      ('(def msg (label 15)) ;{(defn label (n) (if (and (= (mod n 3) 0) (= (mod n 5) 0)) "both" "no"))} {(printf "~a" msg)}','both'),
      (rainbo('literal ~a "ok"\n'),'literal ~a "ok"\n')
    ],'esolangs.org/w/index.php?title=Rainbo&oldid=197872')
