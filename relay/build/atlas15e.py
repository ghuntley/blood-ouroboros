def grits(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and "'" not in s
    return ":'"+s[:-1]+"'\n"
wrap={'grits':grits}
labels={'grits':['Grits','Janeway Grits v0.7 subset / CPython WASI']}
def register(reg):
    reg('grits','python',['-B','/tools/atlas15e/main.py'],[
        ('%n.42\n[n]\nn.2\n:$\n:(n*3)','42\n6\n'),
        ("%msg.'abc'\n(msg)\nmsg.99\n~:;show\nshow ^",'abc\n'),
        ("%i.3\n??i.0{i.(i-1)}\n?i.0{:'end'|:'oops'}",'end\n'),
        ("%a.[3 5 7]\n:a_*\n:a_1\n:{'hello'-'l'}",'3\n5\nheo\n'),
        (grits('hello\n'),'hello\n')
    ],'esolangs.org/w/index.php?title=Grits&oldid=40950')
def tandem_no_apostrophe(s):
    import atlas15d
    return atlas15d.tandem(s).replace("'", r"\{0027}")
wrap['tandem']=tandem_no_apostrophe
