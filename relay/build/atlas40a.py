def jinx(text):
    assert not any(c in text for c in ['"', '\r', '\x00'])
    return 'import core\n'+''.join(('write line "' if i else 'write "')+t+'"\n' for t,i in chunks(text))
def chunks(text):
    parts=text.split('\n')
    for n,t in enumerate(parts):
        if t or n+1<len(parts):yield t,n+1<len(parts)
wrap={'jinx':jinx}
labels={'jinx':['jinx','Local James Boer Jinx counted-loop and core I/O subset / CPython WASI']}
tests=[
 ('import core\nset n to 4\nloop i from 1 to 4\nincrement n by i * 2\nend\nwrite n\n','24'),
 ('import core\nloop k from 4 to 1\nwrite k\nend\n','4321'),
 ('import core\nset greeting to "Hi"\nwrite line greeting + "!"\nwrite 2 + 3 * 4\n','Hi!\n14'),
 (jinx('A\\B\n\nend'),'A\\B\n\nend')]
def register(reg):
    reg('jinx','python',['-B','/tools/atlas40a.py'],tests,'github.com/JamesBoer/Jinx')

class JinxSource(str):pass
def linked(item):
    p=JinxSource(jinx(item))
    p.fallacy=item
    return p
def art(s):
    import teamluaad
    if not isinstance(s,JinxSource):return teamluaad.art(s)
    p=teamluaad.art(s.fallacy)
    assert p.count('startscr out %sascii end endscr')==1
    return p.replace('startscr out %sascii end endscr',r'import core\010write line \034startscr out %sascii end endscr\034')
wrap['jinx']=linked
