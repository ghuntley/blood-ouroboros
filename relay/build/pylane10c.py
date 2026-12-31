def literal(text):
 n=0
 while '"'+("'"*n) in text or '{'*(n+1) in text:
  n+=1
 return "'"*n+'"'+text+'"'+"'"*n
def candy(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and len(s)>2
 return 'b = use "Builtins"\nmain := { env -> env.stdout (b.textConcatenate '+literal(s[0])+' '+literal(s[1:-1])+') }\n'
wrap={'candy':candy}
labels={'candy':['Candy','Original Candy expression interpreter on CPython WASI']}
def register(reg):
 reg('candy','python',['-B','/tools/pylane10c/run.py'],[
 ('join a b = "{a}{b}"\nreverse = { x y -> join y x }\nmain := { e -> e.stdout (reverse "abc" "xyz") }\n','xyzabc\n'),
 ('b = use "Builtins"\nmerge = b.textConcatenate\nmain env := env.stdout ("AB" | merge "cd")\n','ABcd\n'),
 (candy('a"B" {x}\n'),'a"B" {x}\n')],'github.com/candy-lang/Candy/tree/60e9f7b3ca88fe8e8fcd237a14d4be965b9ba650')
