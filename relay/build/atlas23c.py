def encode(s):
    import re
    level=0
    for mark in re.finditer(r'[\[\]]',s):
        level+=1 if mark[0]=='[' else -1
        assert level>=0
    assert not level
    return '['+s+']^\n'
wrap={'cantor':encode}
labels={'cantor':['Cantor','Cantor stack tape / CPython WASI']}
controls=[('[first]#2[second]>2^>-2^','firstsecond'),
 ('[x]=0=1^>1^>-1^','xxx'),
 ('[[Hello]^]#-2>-2!','Hello'),
 ('[ha]=0+^','haha'),
 (encode('a[b[c]]\n42\n'),'a[b[c]]\n42\n')]
def register(reg):
    reg('cantor','python',['-B','/tools/atlas23c/cantor.py'],controls,'github.com/JosephOziel/cantor/tree/0b6763e6b9b5fe038b53a96bce603248beecb335')
