def encode(s):
    assert '\r' not in s
    return 'set item "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"\nout item\n'
wrap={'plaincore':encode}
labels={'plaincore':['PlainCore','Local PlainCore variable and tape interpreter / CPython WASI']}
controls=[
 ('set a,b 6,7\nmul a b\nout a','42'),
 ('set i 3\nlabel count\nout i\nadd i -1\njnz count i>0','321'),
 ('set word "hi hi"\nset result ""\ntrans word [hi:?,hi:!] result\nout result','? ?'),
 ('set msg "YES"\ntape aaac\ncmp __c__=2\nout msg\ncmp True\ntape o','3'),
 (encode('Line "one"\nLine two\\q\n'),'Line "one"\nLine two\\q\n')]
def register(reg):
 reg('plaincore','python',['-B','/tools/atlas27f.py'],controls,'esolangs.org/wiki/PlainCore')
