def redefsym(s):
    return '[S][;$]=['+s.replace('\\','\\\\').replace('[','\\[').replace(']','\\]')+']S\n'
wrap={'redefsym':redefsym}
labels={'redefsym':['Redefine Symbol','ChuckEsoteric08 / original Python interpreter']}
def register(reg):
    reg('redefsym','python',['-B','/tools/atlas14f/main.py'],[
        ('[S][;$]=[a][b]SS','ba'),
        ('[X][%+]=[a][b]X;','ab'),
        ('[D]["]=[x]D+;','xx'),
        ('[first][second]$.;','second'),
        (redefsym('x[a]b\\\n'),'x[a]b\\\n')
    ],'esolangs.org/w/index.php?title=Redefine_Symbol&oldid=166827')
