def powerfx(s):
    assert s.endswith('\n') and '\r' not in s
    fields=[]
    for line in s[:-1].split('\n'):
        fields.extend(['"'+line.replace('"','""')+'"','Char(10)'])
    return 'Concatenate('+','.join(fields)+')\n'
wrap={'powerfx':powerfx}
labels={'powerfx':['Microsoft Power Fx','Power Fx scalar formula subset / Python WASI']}
samples=[('Sum(6*6,Mod(13,7))','42'),('If(2<1,1/0,Upper(Mid("abcd",2,2)) & Char(33))','BC!'),('Substitute("food","oo","ee")','feed'),(powerfx('a"b\nπ\n'),'a"b\nπ\n')]
bad=['If(2,','1 + 3 2','Char(999)']
def register(reg):
    reg('powerfx','python',['-B','/tools/nova51a/powerfx.py'],samples,'learn.microsoft.com/en-us/power-platform/power-fx/expression-grammar')
