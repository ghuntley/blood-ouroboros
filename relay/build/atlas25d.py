"""Y, by Conor O'Brien. Use the repository implementation's link and string semantics."""
import re
codes={'"':'48*2+#','\\':'9a*2+#','`':'c8*#'}
def emit(s):
    assert s.endswith('\n') and s.isascii()
    parts = [codes[x] if x in codes else '"'+x+'"' for x in re.findall(r'[^"\\`]+|["\\`]',s[:-1])]
    return ((''.join(parts)+'r') if parts else '""')+'Cpx\n'
labels={'yconor':["Y (Conor O'Brien)",'Local Y link interpreter / CPython WASI']}
wrap={'yconor':emit}
def register(reg):
    reg('yconor','python',['-B','/tools/atlas25d/run.py'],[
        ('6C7*gx','42\n'),
        ('1D"ok"gx','ok\n'),
        ('0F4a+gx','14\n'),
        ('2M"skip"gC"right"gx','right\n'),
        ('"abc"3*gx','abcabcabc\n'),
        ('"a""b"rCpx','ab\n'),
        (emit('"Z"\\`\nXYZ\n'),'"Z"\\`\nXYZ\n')],'github.com/ConorOBrien-Foxx/Y/tree/d80ff08e4d5f3e0d7e6b60f2cb6a20fe9d09df24')
