def emit(s):
    assert s.endswith('\n') and not any(w in s for w in (' with ','unite ','||||====','\r'))
    result=[]
    for line in s[:-1].split('\n'):
        a,sep,b=line.partition(' ')
        assert sep and a and b
        result.append('unite '+a+' with '+b+'\nprint\n')
    return ''.join(result)
labels={'unite':['UNITE','UNITE concatenation register interpreter / CPython WASI']}
wrap={'unite':emit}
checks=[
('unite Hello, with World!\nprint','Hello, World!\n'),
('unite old with data\nunite new with value\nprint\nprint','new value\nnew value\n'),
('print\nunite A with B with C\nprint','\nA B C\n')]
def register(reg):
    reg('unite','python',['-B','/tools/spire48615b/unite.py'],checks,'esolangs.org/w/index.php?title=UNITE&oldid=84672')
