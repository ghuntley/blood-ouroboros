def encode(s):
    assert s.endswith('\n')
    return 'Print(`'+s[:-1].replace('`','` $ "`" $ `')+'`)\n'
wrap={'suneido44':encode}
labels={'suneido44':['Suneido','Suneido string expressions and Print / Python WASI']}
controls=[
('name = "turtle"\nPrint(name.Substr(1,3) $ "!")\n','urt!\n'),
('Print(65.Chr() $ 66.Chr())\n','AB\n'),
('s = "hi" $ "you"\nPrint(s.Size())\n','5\n'),
(encode('x\n"\\`y\n'),'x\n"\\`y\n')]
def register(reg):
    reg('suneido44','python',['-B','/tools/orbit44b/run.py'],controls,'suneido.com/the-suneido-programming-language/')
