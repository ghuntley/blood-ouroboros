def knight(s):
    assert s.endswith('\n') and not s[:-1].endswith('\\')
    quote="""'"'"""
    parts=s[:-1].split('"')
    return 'O '+(' + '+quote+' ').join(['+ "'+t+'"' for t in parts[:-1]]+['"'+parts[-1]+'"'])+'\n'
wrap={'knight':knight}
labels={'knight':['Knight','knight-lang/rust (knightrs 0.9.9)']}
def register(reg):
    reg('knight','teamrustknight',[],[
        ('O * 6 7','42\n'),
        ('; = a 10 O + a 5','15\n'),
        (knight('alpha "world"\na\\b\n'),'alpha "world"\na\\b\n')],'github.com/knight-lang/rust')
