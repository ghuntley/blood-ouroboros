import json
def main(body):return 'fun main() : IO -> Unit { '+body+' }\n'
def emit(s):
    assert s.isascii()
    return main('let text: String = '+json.dumps(s)+'; print(text);')
wrap={'kima':emit}
labels={'kima':['kima','Independent Kima typed function subset / CPython WASI']}
controls=[
(main('let a: Int = 6; print(a*7);'),'42'),
(main('var x=0; while(x<3){ print(x); x=x+1; };'),'012'),
('fun greet(x: String) -> String { "Hi " + x; }\n'+main('print(greet("Ada"));'),'Hi Ada'),
(main('print(at(1,"ABC")); print(length("xyz"));'),'B3'),
(emit('ab"c\\d\ne'),'ab"c\\d\ne')]
def register(reg):
    reg('kima','python',['-B','/tools/comet01a.py'],controls,'gitlab.com/michalis_pardalos/Kima/-/tree/2d9bfb44d873795108789910c4b374059786c0e4')
