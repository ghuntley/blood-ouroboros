import json
def main(e):
    return 'Main { main -> BS { '+e+'; } }\n'
def encode(s):
    return main(json.dumps(s,ensure_ascii=False))
wrap={'lii':encode}
labels={'lii':['Lii','immutable class and closure subset / CPython WASI']}
controls=[
(main('"a".append("b").append("c").toString'),'abc'),
('Function { call(BS x) -> BS; }\n'+main('^Function { call(BS a) -> BS { a.append(a); } }.call("xy")'),'xyxy'),
('Base { say -> BS { "old"; } } Child : Base { say -> BS { "new"; } }\n'+main('^Child {}.say'),'new'),
(main('^Object { outer(BS x) -> BS { ^Object { inner(BS y) -> BS { x.append(y); } }.inner("!"); } }.outer("ok")'),'ok!')]
def register(reg):
    reg('lii','python',['-B','/tools/comet56b/lii.py'],controls,'esolangs.org/w/index.php?title=Lii&oldid=96886')
