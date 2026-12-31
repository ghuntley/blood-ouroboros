import re
def brasca(s):
    assert '\0' not in s
    # Protect the literal delimiters as well as brackets read by the upstream loop prepass.
    emit={'"':'E2+',chr(96):'h{','\n':'l','\r':'L','[':'H9-',']':'H7-',"'":'E7+'}
    return ''.join(emit[t] if t in emit else chr(96)+t+chr(96) for t in re.split(r"""(["\x60\n\r\[\]'])""",s) if t)+'0,[o]\n'
wrap={'brasca':brasca}
labels={'brasca':['BRASCA','Independent BRASCA stack and loop interpreter / CPython WASI']}
controls=[
('67*n','42'),('DaAbBo','A'),('3[:n{]','321'),
(chr(96)+'abc'+chr(96)+',ooo','abc'),('32>n','1'),
(brasca('a "test" [b]\n'),'a "test" [b]\n')]
def register(reg):
    reg('brasca','python',['-B','/tools/orbit11c/main.py'],controls,'github.com/SjoerdPennings/BRASCA/tree/86db0e4d52d405bf68fcf2fb9ddfe602b65f8946')
