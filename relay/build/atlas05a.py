import re
def encode(s):
    assert s.isascii()
    # Protect Stata macro metacharacters and use display's character directives.
    # Keep slash runs compact across enclosing quoting layers.
    parts = re.split(r'([\x00-\x1f\x7f"$`]|\\{3,65535})',s)
    def format_piece(i,t):
        if i%2==0: return '"'+t.replace('\\','\\\\')+'"'
        if len(t)>1: return '_dup(%d) _char(92)'%len(t)
        return '_char(%d)'%ord(t)
    body = ' '.join(format_piece(i,t) for i,t in enumerate(parts) if t)
    return 'display _asis '+body+' _continue\n'
wrap={'stata':encode}
labels={'stata':['Stata','Stata do-file scalar and display subset / CPython WASI']}
controls=[
 ('scalar x = 3+2*5\nscalar n = (x+1)*3\ndisplay n\n','42\n'),
 ('scalar s = "Hi"+"!"\ndisplay _dup(2) s _skip(1) _char(65) _continue\n','Hi!Hi! A'),
 ('display 3^2 + 4\ndisplay (7-2)*4\n','13\n20\n'),
 (encode('a "\\$x `q\'\t\n'),'a "\\$x `q\'\t\n')]
def register(reg):
    reg('stata','python',['-B','/tools/atlas05a/stata.py'],controls,'www.stata.com/manuals/pdisplay.pdf')
