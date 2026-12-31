def flamepl(s):
    assert s.endswith('\n') and '"""' not in s and not s[:-1].endswith('"')
    return 'source <- """'+s[:-1]+'"""\nprint(source)\n'
wrap={'flamepl':flamepl}
labels={'flamepl':['FlamePL','FlamePL 1.4 / independent Python interpreter']}
def register(reg):
    reg('flamepl','python',['-B','/tools/atlas14b/main.py'],[
        ('x <- 2 ^ 3 ^ 2 print(x)','512\n'),
        ('i <- 6 n <- 1 while i > 1 do n <- n*i i <- i-1 end print(n)','720\n'),
        ('x <- 1.75 + 0.25 if x = 2 then print("yes") else print("no") end','yes\n'),
        ('p <- "a" print(p + "b")','ab\n'),
        (flamepl('a"b\\c\nd\n'),'a"b\\c\nd\n')
    ],'esolangs.org/w/index.php?title=FlamePL&oldid=196697')
