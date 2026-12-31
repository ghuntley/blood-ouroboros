def englisht(s):
    assert s.endswith('\n')
    return 'make broadcast say\n'+''.join('broadcast '+x+'\n' for x in s[:-1].split('\n'))
wrap={'englisht':englisht}
labels={'englisht':['Englisht','Redisnotblue / independent Python interpreter']}
def register(reg):
    reg('englisht','python',['-B','/tools/orbit14c/main.py'],[
        ('make total forty add one multiply two\nsay total\nusing say total','total\n42\n'),
        ('Please make print say\nprint Hello!\nusing numbers say seventy-four','Hello!\n74\n'),
        ('repeat\nmake i i plus one\nusing say i\nif i minus three otherwise say Done.','1\n2\n3\nDone.\n'),
        ('make answer six multiply seven\nmake temp answer\nusing say temp','42\n'),
        (englisht('A  b\n\n"if"\n'),'A  b\n\n"if"\n')
    ],'esolangs.org/w/index.php?title=Englisht&oldid=199430')
