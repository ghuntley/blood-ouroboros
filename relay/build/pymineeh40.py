def hyprkien(s):
    assert s.endswith('\n') and all(ord(c)<256 for c in s)
    body=s[:-1].translate(str.maketrans({'\\':r'\\','"':r'\q','#':r'\h','@':r'\l',';':r'\s','\n':r'\n','\t':r'\t'}))
    return '#legacy10\npush "'+body+'";invoke print\n'
wrap={'hyprkien':hyprkien}
labels={'hyprkien':['Hypr (kienerxyzzy)','kienerxyzzy/hypr']}
files={'hyprkien':'run'}
samples={'hyprkien':[('push "Hello, World!";invoke print','Hello, World!\n'),('push 6 * 7;invoke print','42\n')]}
def register(reg):
    reg('hyprkien','python',['-B','/tools/pymineeh40/run.py'],samples['hyprkien'],'github.com/kienerxyzzy/hypr')
