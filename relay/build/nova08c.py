def philosophy08(s):
    assert s.endswith('\n') and ']' not in s and '\r' not in s
    content=''.join('presocratic.Anaximines['+line+']\n' for line in s[:-1].split('\n'))
    return 'Why x=1?\nIf (x=1) moral [\n'+content+']\ndebate [\nIs there a god?\n]\n'
wrap={'philosophy08':philosophy08}
labels={'philosophy08':['Philosophy Script','Original conditional statement interpreter / CPython WASI']}
negative={'philosophy08':('If (x=1) moral [\n]\n','missing debate')}
def register(reg):
    reg('philosophy08','python',['-B','/tools/nova08c/main.py'],[
       ('Why x=42?\nWhy y=x?\nWhy x=1?\npresocratic.Anaximines[Value: ]&y','Value: 42\n'),
       ('Why x=0?\nIf (x=1) moral [\nWhy y=0?\n]\ndebate [\nWhy y=42?\n]\npresocratic.Anaximines[]&y','42\n'),
       ('@ test\npresocratic.Anaximines[yes]\nIs there a god?\npresocratic.Anaximines[no]','yes\n'),
       (philosophy08('1\n\n$3\n'),'1\n\n$3\n'),
    ],'esolangs.org/w/index.php?title=Philosophy_Script&oldid=126328')
