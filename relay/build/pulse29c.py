import json
def encode(s):
    assert s.endswith(' \n')
    return '(print '+json.dumps(s[:-2],ensure_ascii=False)+')\n'
wrap={'connery':encode}
labels={'connery':['Connery','Local S-expression and Q-expression evaluator / CPython WASI']}
tests=[('(def {nums} (list 7 8 9)) (print (eval (head (tail nums))))','8 \n'),('(def {x} 6) (print (* x 7) (if (> x 3) {"yay"} {"nay"}))','42 yay \n'),('(print (eval {+ 1 2 3}))','6 \n'),(encode('ok \n'),'ok \n')]
def register(reg):reg('connery','python',['-B','/tools/pulse29c/main.py'],tests,'github.com/willcipriano/Connery/tree/b28336a1f109f309362a16e32106398e5ff41478')
