def encode(s):
    assert s.isascii() and '\r' not in s
    return 'var text is "'+s.translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t',12:'\\f'})+'"\nsay concat text ""\n'
wrap={'myscript':encode}
labels={'myscript':['MyScript','Local fixed-arity prefix, array and loop subset / CPython WASI']}
controls=[
    ('say add 2 multiply 4 subtract 5 2','14'),
    ('var a is [3, 7, 11]\nvar i is 0\nvar total is 0\nwhile less i arrlen a,\n  total is add total itemat a i\n  i is add i 1\nsay total','21'),
    ('say concat itemat ["one","two"] 1 "!"','two!'),
    ('say not equals 1 2','yes'),
    (encode('a"b\\c\n\t'),'a"b\\c\n\t')]
def register(reg):
    reg('myscript','python',['-B','/tools/atlas04b/myscript.py'],controls,'esolangs.org/wiki/MyScript')
