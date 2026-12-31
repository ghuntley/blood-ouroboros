def charly(s):
    assert not any(ord(c)<32 and c not in '\n\r\t' for c in s)
    text=s.translate(str.maketrans({'\\':'\\\\','\n':'\\n','\r':'\\r','\t':'\\t','"':'\\"'}))
    return 'func show(x) { write(x) } show("'+text+'")\n'
wrap={'charly':charly}
labels={'charly':['charly','Charly 0.3 expression and function subset / CPython WASI']}
controls=[
('func product(a,b) { a*b } print(product(6,7))','42\n'),
('let n = 3\nfunc triple(n) { return $0 * 3 }\nprint(triple(n+1),n)','12\n3\n'),
('const text = "  hello   "\nwrite(text.trim().reverse())','olleh'),
('func f(x) { x + 1 }\nprint(typeof f, typeof 25, typeof "hi")','Function\nNumeric\nString\n'),
(charly('a"\\b\n☀\tend'),'a"\\b\n☀\tend')]
def register(reg):
    reg('charly','python',['-B','/tools/orbit11b/main.py'],controls,'github.com/charly-lang/charly/tree/8ccd08f477e7e930be379d2bb9485c6a0ce5602b')
