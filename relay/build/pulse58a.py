import json
def encode(s):
    assert s.isascii()
    return json.dumps(s)+' cout <<;\n'
wrap={'postcexpr':encode}
labels={'postcexpr':['++C','PostC expression, declaration and stream subset / CPython WASI']}
controls=[
 ('x int 6 =; y int x 7 * =; endl y "answer " cout << << <<;','answer 42\n'),
 ('x int 9 =; { x x 1 - =; x cout <<; } (x 6 >) while;','876'),
 ('word string "hello" =; { word cout <<; } (word "hello" ==) if;','hello'),
 (encode('Hi!"\\\n'),'Hi!"\\\n')]
def register(reg):
    reg('postcexpr','python',['-B','/tools/pulse58a/postc.py'],controls,'esolangs.org/w/index.php?title=%2B%2BC&oldid=101896')
