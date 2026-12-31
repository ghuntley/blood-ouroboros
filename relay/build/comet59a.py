import re
def agspl(s):
    assert s.isascii()
    quote='"' if s.count('"')<=s.count("'") else "'"
    special=re.compile('['+quote+'\\x00-\\x1f\\x7f]')
    code=[]
    pos=0
    for m in special.finditer(s):
        if m.start()>pos:code.extend([quote,s[pos:m.start()],quote,'.'])
        code.append(str(ord(m[0]))+',')
        pos=m.end()
    if pos<len(s):code.extend([quote,s[pos:],quote,'.'])
    return ''.join(code)+'\n'
wrap={'agspl':agspl}
labels={'agspl':['AGSPL','Typed stack, arrays and function blocks / CPython WASI']}
tests=[
 ('3:b {;b 0>}{& ;b . ;b 1-:b}#','321'),
 ('[1 2 3] {7*} + × .','42'),
 ('"ab" "xyz" * . 32, "xy" 1+ .','aaabbb yz'),
 ('5! . 10, {2 3 × .}2v','120\n88'),
 (agspl('\\abc"\'d\ne\t'), '\\abc"\'d\ne\t')]
def register(reg):
    reg('agspl','python',['-B','/tools/comet59a/agspl.py'],tests,'esolangs.org/w/index.php?title=AGSPL&oldid=191764')
