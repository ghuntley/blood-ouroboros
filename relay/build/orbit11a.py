def kabap(text):
    assert text.endswith('\n') and len(text)>1 and not any(c in text[:-1] for c in '"\n\r')
    return 'return = "'+text[:-1]+'";\n'
wrap={'kabap':kabap}
labels={'kabap':['Kabap','Kabap Java scalar and return semantics / CPython WASI']}
controls=[
('$a = 6; $B = 7; return = $A * $b;','42\n'),
('return = 20 - 8 - 3;','15\n'),
('$v = "Ok"; return = $v << ":" << 2 + 3;','Ok:5\n'),
('return = "Test" == "test";','1\n'),
('return = 42 / 0;','0\n'),
('return = "first"; return = "final";','final\n'),
(kabap("!a;b$Z\\0=\n"),"!a;b$Z\\0=\n")]
def register(reg):
    reg('kabap','python',['-B','/tools/orbit11a/main.py'],controls,'github.com/KabapLang/KabapJava/tree/c367f4910525297fd4551d0546c220006a4e75ee')
