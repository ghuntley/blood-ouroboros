import json
def encode(s):
    assert s.endswith('\n')
    return 'print('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'saturnus':encode}
labels={'saturnus':['Saturnus','imperative expression and loop subset / CPython WASI']}
controls=[
('let x = "a"; x ++= "b"; print(x ++ "c");','abc\n'),
('let n = 1; while n < 4 { print("i = " ++ n); n += 1; }','i = 1\ni = 2\ni = 3\n'),
('let x = 2; loop { x += 1; if x > 4 { print(x); return true; } }','5\n'),
('let x = 3 * 2 ** 3 + 1; print(x);','25\n')]
def register(reg):
    reg('saturnus','python',['-B','/tools/comet56c/saturnus.py'],controls,'esolangs.org/w/index.php?title=Saturnus&oldid=119783')
