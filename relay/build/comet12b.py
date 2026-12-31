def maybebat(s):
    assert s.endswith('\n') and ';' not in s and '%' not in s and '\n' not in s[:-1]
    return 'print[maybe];'+s
wrap={'maybebat':maybebat}
labels={'maybebat':['Maybebat','Maybebat statements and control flow / CPython WASI']}
def register(reg):
    reg('maybebat','python',['-B','/tools/comet12b/main.py'],[
        ('print[maybe];hello, world!', 'hello, world!\n'),
        ('variable[set];x;0\nlabels[label];top\nvariable[math];x;%x%+1\nprint[maybe];%x%\nif[batch];%x%;LSS;3;top','1\n2\n3\n'),
        ('variable[set];/a y;6*7\nif[goto];%y%;42;ok\nprint[maybe];wrong\nlabels[label];ok\nprint[maybe];answer=%Y%','answer=42\n')
    ],'github.com/MaksimKayumov/MaybeBat/blob/HEAD/Tutorial.md')
