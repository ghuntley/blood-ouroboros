def emit(s):
    assert s.isascii() and 'ts[:' not in s
    parts=[]
    for i,p in enumerate(s.split('"')):
        if i:parts.append("'\"'")
        if p:parts.append('"'+p+'"')
    return ' '.join(parts)+'\n'
wrap={'yfeso':emit}
labels={'yfeso':['An esolang made by yoshifan66 that probably no one will ever use or mention','Independent YFESO variables, loops, conditionals and output / CPython WASI']}
controls=[("''!cba''",'abc!\n'),('_:a:~2 !:a: :a:*3 when [:a: === 6] ("yes") {"no"}','yes'),('_:n:~0 ^Pneumoultramicroscopicsilicovolcanoconiosis 3 [ !:n: :n:+1 "ts[:n:]" ]','123'),(emit('ab""c\nend'),'ab""c\nend')]
def register(reg):
    reg('yfeso','python',['-B','/tools/pulse01c.py'],controls,'esolangs.org/w/index.php?oldid=208136')
