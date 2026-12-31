import re
def az(s):
    assert s.isascii() and '\0' not in s
    if not any(c in s for c in ('$', '#', '\r', '\t')):
        return 'A34 B10 b"'+s.replace('"','$A').replace('\n','$B')+'".\n'
    return ' '.join('a%d.'%ord(t) if len(t)==1 and t in '"#$\n\r\t' else 'b"'+t+'".' for t in re.findall(r'[^"#$\n\r\t]+|["#$\n\r\t]',s))+'\n'
labels={'az':['Az','Sean Pringle Az C interpreter / WASI']}
wrap={'az':az}
def register(reg):
    reg('az','pulse03a',[],[
        ('a42 b1 a+ #','43'),
        ('a3 b1- [ a? a# b a+ ]','321'),
        ('j42 n"world" a{ "hello $N #J". };','hello world 42'),
        ('alpha 16 beta 26 alpha+#','42'),
        (az('a"b#c$d\ne\n'),'a"b#c$d\ne\n')],'github.com/seanpringle/az/tree/529cd4a6d24bf85b1199d4706ec1834610bb6399')
