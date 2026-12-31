def source(s):
    assert s.endswith('\n') and '\r' not in s
    return ''.join(('print '+line+'\n' if line else '')+'linebreak\n' for line in s[:-1].split('\n'))
wrap={'tuvars':source}
labels={'tuvars':['Tuvars','Tuvars console and branching subset / CPython WASI']}
controls=[
 ('goto 3\nprint wrong\nnumber a\nlinebreak\nclose\nprint wrong\n','0\n'),
 ('if a\nprint bad\nifnot b\nprint yes\nlinebreak\n','yes\n'),
 (source('A B\n\nC\n'),'A B\n\nC\n')]
def register(reg):
    reg('tuvars','python',['-B','/tools/orbit02d/tuvars.py'],controls,'esolangs.org/w/index.php?title=Tuvars&oldid=123052')
