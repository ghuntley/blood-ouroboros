def pteryx(s):
    esc={'\\':r'\\',"'":r"\'",'"':r'\x22','\n':r'\n','\r':r'\r'}
    return "print '"+s.translate(str.maketrans(esc))+"'"
wrap={'pteryx':pteryx}
labels={'pteryx':['Pteryx','PSTF document and fraction subset / CPython WASI']}
def register(reg):
    reg('pteryx','python',['-B','/tools/orbit16d/pteryx.py'],[
        ('print flip "stressed"','desserts'),
        ('push (6,7)\nprint first swap pop','7'),
        ('print first 12/18,second 12/18','23'),
        ('print flip False','True'),
        (pteryx("abc'\n\""),"abc'\n\"")
    ],'esolangs.org/w/index.php?title=Pteryx&oldid=167066')
