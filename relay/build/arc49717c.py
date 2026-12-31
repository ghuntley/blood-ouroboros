def emit(s):
    assert "'" not in s and '\n' not in s
    return ">'"+s+"'§p?/|\n"
wrap={'egnufeb17':emit}
labels={'egnufeb17':['Egnufeb','FIFO string mode, variables, arithmetic and section jumps / CPython WASI']}
controls=[(emit('Hi'),'Hi'),(">d(x)[ab]{x}'c'ppp|",'abc'),(">'67'*§p?/|",'42'),(">'123'p§p?/|",'123'),(">v\n >'q'p|",'q')]
bad=['>p|',">'abc",'>/|']
def register(reg):
    reg('egnufeb17','python',['-B','/tools/arc49717c/main.py'],controls,'esolangs.org/w/index.php?title=Egnufeb&oldid=147181')
