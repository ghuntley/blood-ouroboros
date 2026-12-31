def encode(s):
    assert s.endswith('\n') and '"""' not in s and '\n' not in s[:-1]
    return 'sag """'+s[:-1]+'"""\n'
wrap={'kiste':encode}
labels={'kiste':['Kiste','German variable, arithmetic and text expression interpreter / CPython WASI']}
tests=[('sag 5 + 3 * 4','17\n'),('nimm gruß = "Hi"\nsag gruß + "!"','Hi!\n'),('nimm n = 2\nn = n + 1\nsag n * 14','42\n'),('sag """A\\B"""','A\\B\n')]
bad={'kiste':'sag 5 + "a"'}
def register(reg):
    reg('kiste','python',['-B','/tools/ivy50620b.py'],tests,'kiste-lang.org/de/buch/10-texte-strings-im-detail/')
