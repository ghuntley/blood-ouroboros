import teamjsad
def emit(s):
    assert '"' not in s and '\n' not in s and '!' not in s and 'n' not in s
    item=teamjsad.Program('°> p "'+s+'" &#')
    if hasattr(s,'target'):item.target=s.target
    return item
def scheme(s):
    program=teamjsad.scheme(s)
    return program.replace('(for-each','(display (integer->char 176))(display "> p \\"") (for-each')+'(display "\\" &#")'
wrap={'baller17':emit}
labels={'baller17':['Baller','Single eastbound ball arithmetic, countdown loops and output / CPython WASI']}
controls=[('°>10(n<7 p "n" n-1) p "GO!" &#','10987GO!'),('°>8 n+7 nx3 n-3 p "n" &#','42'),('°>3(n<1 p "x" n-1) &#','xxx'),('°>99 n%8 p "n" &#','3'),(emit('0101010'),'0101010')]
bad=['°> p "hi"','°> n/0 &#','°>^&#']
def register(reg):
    reg('baller17','python',['-B','/tools/spire48617f/grid.py'],controls,'esolangs.org/w/index.php?title=Baller&oldid=194528')
