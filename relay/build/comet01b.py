import json
def emit(s):
    assert s.isascii()
    return 'payload = '+json.dumps(s)+';\nSystem.out.print(payload);\n'
wrap={'mvel':emit}
labels={'mvel':['MVEL','Independent MVEL 2 expression and collection subset / CPython WASI']}
controls=[
('xs=[3,4,5]; result=0; foreach (x : xs) {result=result+x*x;} System.out.println(result);\n','50\n'),
('name=" abcd "; System.out.print(name.trim().substring(1,3).toUpperCase());\n','BC'),
('xs=[6,7]; if(xs.size()==2){System.out.print(xs[0]*xs[1]);}\n','42'),
('x=3; System.out.println(x>1 ? "many" : "one");\n','many\n'),
(emit('a"bc\\d\nef\n'),'a"bc\\d\nef\n')]
def register(reg):
    reg('mvel','python',['-B','/tools/comet01b.py'],controls,'github.com/mvel/mvel')
