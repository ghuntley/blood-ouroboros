import json
def encode(s):return 'MOV '+json.dumps(s,ensure_ascii=False)+'\nJE\n'
wrap={'biiti':encode}
labels={'biiti':['BIITI','Independent default-mode stack machine / CPython WASI']}
t='a"b\\\ncd\n'
controls=[('MOV 8\nMOV 5\nJG\nADD\nJLE\nJE\n','9'),('MOV 1\nMOV "abc"\nREAD\nJMP\nDIV\nDIV\nJL\nJE','bb'),('MOV 3\nJMP\nDIV\nJE\nDIV\nMOV 1\nJG\nJMP\nDIV\nMOV 0\nMUL\nJGE\nSUB 3\n','321'),(encode(t),t)]
negative='MOV 1\nJL\nJE\n'
def register(reg):
 reg('biiti','python',['-B','/tools/nova54b/biiti.py'],controls,'esolangs.org/w/index.php?title=BIITI&oldid=142916')
