def oshd(s):
    assert s.endswith(' \n')
    t=s[:-2]
    assert ' '.join(t.split())==t and not set(t.split()).intersection({'"','if','then','{','}'})
    return '" '+t+' " print \n'
wrap={'oshd':oshd}
labels={'oshd':['Oshd','OSHD stack and compilation subset / CPython WASI']}
def register(reg):
    reg('oshd','python',['-B','/tools/atlas16b/oshd.py'],[
        ('6 7 * print','42 \n'),
        ('square { dup * } 6 square print','36 \n'),
        ('7 >r 5 r@ < if r> 6 * print then','42 \n'),
        ('word " two words " strcat print','wordtwo words \n'),
        (oshd('Hello, World! \n'),'Hello, World! \n')
    ], 'github.com/TocnoWamGovoriyYaNeHacer201145/oshd-lang/tree/574b3d46374de7eae3de60eb73f8e98f5f5703db')
