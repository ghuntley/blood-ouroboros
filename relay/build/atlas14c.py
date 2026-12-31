def palette(s):
    assert s.endswith('\n')
    return ''.join('BOTTLE 1 = text '+line+'\nPAINT USING BOTTLE 1\n' for line in s[:-1].split('\n'))+'WASH\n'
wrap={'palette':palette}
labels={'palette':['Palette','ShanePaton / independent Python interpreter']}
def register(reg):
    reg('palette','python',['-B','/tools/atlas14c/main.py'],[
        ('BLEND 47 2 1 1\nSUBTRACT 53 2 1 2\nPAINT USING BOTTLE 1\nPAINT USING BOTTLE 2\nWASH','50\n50\n'),
        ('BOTTLE 3 = text first\nBOTTLE 3 = text last\nPAINT USING BOTTLE 3\nWASH\nPAINT never','last\n'),
        ('BLEND 20 22 10\nPAINT USING BOTTLE 10\nPAINT    hi','42\n   hi\n'),
        (palette('a."#\n\nb\n'),'a."#\n\nb\n')
    ],'esolangs.org/w/index.php?title=Palette&oldid=83718')
