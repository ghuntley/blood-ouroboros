def encode(s):
    assert s.isascii() and '\0' not in s
    return '"'+s.translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t',13:'\\x0d',126:'\\x7e'})+'" putstring\n'
wrap={'pancakes':encode}
labels={'pancakes':['Pancakes','Pancakes numeric stack and function interpreter / CPython WASI']}
controls=[
('0 loop [ 1 + dup putnum dup 4 >= if [ 2 breaks ] ]','1234'),
('@square [ dup * ] 2.5 square putnum','6.25'),
("'ok dup putchar putstring",'ook'),
('65 66 67 2 swapwith putchar putchar putchar','ABC'),
(encode('a"~\\\t\nb'),'a"~\\\t\nb')]
bad='@f [ 1 ] @f [ 2 ]'
def register(reg):
    reg('pancakes','python',['-B','/tools/comet20b.py'],controls,'esolangs.org/w/index.php?title=Pancakes&oldid=198017')
