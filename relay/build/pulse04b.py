from json import dumps
def rosette(s):
    assert s.isascii()
    return '(ostream-display stdout '+dumps(s)+')\n'
wrap={'rosette':rosette}
labels={'rosette':['Rosette','MCC Rosette sequential expressions and stream primitives / CPython WASI']}
controls=[
('(let [[x 6] [y 7]] (ostream-display stdout (fx* x y)))','42'),
('(seq (ostream-display stdout "ab") (ostream-display stdout (if (fx< 2 3) "c" "no")))','abc'),
('(ostream-display stdout (string-concat "Hello" "!") (fx+ 7 3 1))','Hello!11'),
(rosette('x\n"y"\\'),'x\n"y"\\')]
def register(reg):
    reg('rosette','python',['-B','/tools/pulse04b/main.py'],controls,'github.com/rchain/rchain/tree/25e523580a339db9ce2e8abdc9dcab44618d4c5c/rosette')
