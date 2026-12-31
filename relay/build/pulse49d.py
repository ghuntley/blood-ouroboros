def encode(s):
    assert s.endswith('\n')
    esc={c:'\\u%04x'%c for c in [*range(32),39,92,127]}
    value=s[:-1].translate(esc).replace('"','""')
    return 'Print("'+value+'")\n'
wrap={'alore':encode}
labels={'alore':['Alore','Original core statement interpreter / Python WASI']}
controls=[
('var n = 1\nfor i in 1 to 6\n n *= i\nend\nPrint(n)','120\n'),
('var i = 2; while i > 0; Print(i); i -= 1; end','2\n1\n'),
('def Main()\n var i = 10\n if i < 4\n Print(1)\n elif i == 10\n Print(2)\n else\n Print(3)\n end\nend','2\n'),
("var s = 'a''b'; Print(s + s) -- comment","a'ba'b\n"),
(encode('quote "here";\nnext\n'),'quote "here";\nnext\n')]
negative='var x = 1; if x == 1; Print(x)'
def register(reg):reg('alore','python',['-B','/tools/pulse49d.py'],controls,'github.com/JukkaL/alore/tree/3689e9fdb7e58fee5c87f7fa3471bd735d59b0e8')
