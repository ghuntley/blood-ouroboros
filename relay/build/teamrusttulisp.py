import json
def tulisp(s):
 return '(princ (car-safe (list '+json.dumps(s,ensure_ascii=False)+')))\n'
wrap={'tulisp':tulisp}
labels={'tulisp':['Tulisp','shsms/tulisp 0.32.0']}
def register(reg):
 reg('tulisp','teamrusttulisp',[],[('(let* ((x 6) (y (1+ x))) (princ (* x y)))','42'),('(setq a (list 12 20 7)) (princ (apply #\'+ a))','39'),('(princ (concat "ab" (upcase "cd")))','abCD'),(tulisp('quote"\\\n世界\n'),'quote"\\\n世界\n')],'github.com/shsms/tulisp')
