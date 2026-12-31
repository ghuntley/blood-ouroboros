def encode(s):
    assert s.endswith('\n')
    return '@Pa1\n&a1'+s[:-1].replace('\n','\n&a1')+'\n'
controls=[
    ('|start_white\n+a2a4\n@a2#\n&a2hidden\n&a4shown\n','shown\n'),
    ('@pb3\n&b3Pc5\n&c5works\n','works\n'),
    ('|start_black\n&a7first\n&a2Pd4\n&d4second\n','first\nsecond\n')]
negative='@Pa0'
labels={'dotchess':['.CHE$$','Original .CHE$$ subset / CPython WASI']}
wrap={'dotchess':encode}
def register(reg):
    reg('dotchess','python',['-B','/tools/spire48656f/dotchess.py'],controls,'esolangs.org/w/index.php?title=.CHE%24%24&oldid=147322')
