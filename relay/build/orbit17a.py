def makina(s):
    end=s.endswith('\n')
    data=s[:-1] if end else s
    assert '\n' not in data and '\r' not in data
    return ('>P' if end else '>p')+'\n >t'+data.replace(':','::').replace(';',':;')+';\n'
labels={'makina':['Makina','Ginger Industries / CPython WASI']}
wrap={'makina':makina}
def register(reg):
    reg('makina','python',['-B','/tools/orbit17a/main.py'],[
        ('>P\n >t:Hello, World!;','Hello, World!\n'),
        ('>PH >n7;\n >OO*\n    >n6;','42\n'),
        ('>P\n >L\n  >tHello;','5\n'),
        ('>PH >n2;\n >OOT\n    >tabcd;','c\n'),
        (makina('A:B;C'),'A:B;C')
    ],'esolangs.org/w/index.php?title=Makina&oldid=105071')
