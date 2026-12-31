def rll(s):
    assert s.endswith('\n') and '"' not in s
    return 'print("'+s[:-1]+'");\n'
wrap={'rll':rll}
labels={'rll':['Rust Learning Language','stesim/rust-learning-language']}
def register(reg):
    reg('rll','teamrustks',[],[
        ('func f(n) { return n * 7; } print(f(6));','42\n'),
        ('let s = "Greetings"; print(s);','Greetings\n'),
        (rll('foo\nbar\n'),'foo\nbar\n')
    ],'github.com/stesim/rust-learning-language')
