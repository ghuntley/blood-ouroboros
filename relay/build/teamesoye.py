import json
def appleseed(s):
 assert s.endswith('\n')
 return '(def start! (lambda (e) (print! '+json.dumps(s[:-1],ensure_ascii=False)+')))\n'
wrap={'appleseed':appleseed}
labels={'appleseed':['Appleseed','dloscutoff/appleseed']}
def register(reg):
 reg('appleseed','python',['-B','/tools/teamesoye/main.py'],[('(def start! (lambda (e) (print! (+ 39 3))))','42\n'),(appleseed('abc"\\\n'),'abc"\\\n')],'github.com/dloscutoff/appleseed/tree/85bd58a3adb6c40ce39de23c45696565b0684fa3')
