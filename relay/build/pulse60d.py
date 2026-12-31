def encode(s):
    assert s.isascii()
    for q in ('"""',"'''"):
        if q not in s and not s.endswith(q[0]):
            return 'print(r'+q+s+q+', end <- "");\n'
    raise ValueError('raw triple delimiter')
wrap={'windchaser':encode}
labels={'windchaser':['The Wind Chaser','Prototype objects, strings and decimal expressions / CPython WASI']}
controls=[
('let p <- {name:"Ada"}; let q <- p.clone(); printLn(q.name); q.name <- "Bob"; print(p.name, q.name, sep <- "/", end <- "!");','Ada\nAda/Bob!'),
('let a <- "Hello".to_upper(); printLn(a.substring(1,4)); printLn(a.length);','ELL\n5\n'),
('printLn(2^3*5+2);','42\n'),
(encode('a"b\\n\n\t'),'a"b\\n\n\t')]
negative='let a <- Object.clone(); printLn(a.missing);'
def register(reg):
    reg('windchaser','python',['-B','/tools/pulse60d/wind.py'],controls,'esolangs.org/wiki/The_Wind_Chaser')
