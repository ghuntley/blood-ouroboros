def quicklang(s):
    assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
    return '.out:"'+s[:-1]+'";.end;\n'
wrap={'quicklang':quicklang}
labels={'quicklang':['QuickLang','QuickLang / independent Python interpreter']}
def register(reg):
    reg('quicklang','python',['-B','/tools/atlas14a/main.py'],[
        ('@a = 39; @b = 3; @i = @b .loop:@i{.add:@a;.sub:@i;}.out:@a;.end;','42\n'),
        ('@a=0;.if:@a{.out:5;}.add:@a;.if:@a{.out:"yes";.end;}.out:6;','yes\n'),
        ('@i=3;.loop:@i{.out:@i;.sub:@i;}', '3\n2\n1\n'),
        (quicklang('a;}@.\n'),'a;}@.\n')
    ],'esolangs.org/w/index.php?title=QuickLang&oldid=183354')
