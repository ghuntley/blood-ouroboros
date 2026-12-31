import json
def jac(s):
    assert s.endswith('\n')
    return ('node Line { has text: str; }\n'
            'walker Emit { can start with Root entry { visit [-->]; } '
            'can show with Line entry { print(here.text); } }\n'
            'with entry { root ++> Line(text='+json.dumps(s[:-1])+'); root spawn Emit(); }\n')
wrap={'jac':jac}
labels={'jac':['Jac','Independent Jac graph and walker subset / QuickJS']}
def register(reg):
    reg('jac','qjs',['--std','--script','/tools/orbit08b.js'],controls,'docs.jaseci.org/reference/language/syntax-cheatsheet/')
controls=[
('with entry { x = 7; print(x * 6); }\n','42\n'),
('node N { has n: int; } walker Show { can start with Root entry { visit [-->]; } can see with N entry { print(here.n * 2); visit [-->]; } } with entry { a = N(n=3); root ++> a; a ++> N(n=5); root spawn Show(); }\n','6\n10\n'),
('node Tag { has label: str; } with entry { x = Tag(label="hi"); print(x.label + "!"); }\n','hi!\n'),
(jac('abc"\\def\nghi\n'),'abc"\\def\nghi\n')]
