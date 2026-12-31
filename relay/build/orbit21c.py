def poy(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s
    return 'a\nda'+s[:-1]+'\nb\n' if s.startswith('__INSERT_TABLE__') else 'a'+s[:1]+'\nda'+s[1:-1]+'\nb\n' if len(s)>1 else 'a\nb\n'
wrap={'poy':poy}
labels={'poy':['Poy','Independent upright Poy interpreter / CPython WASI']}
controls=[('aHi\ndab\nb','Hib\n'),('e\naX\nb','\n'),('a7\ne\ndaz\nb','7z\n'),('aone\nd\natwo\nba3\nb','onetwo\n3\n'),('aHello, World!\nb','Hello, World!\n')]
def register(reg):
    reg('poy','python',['-B','/tools/orbit21c/poy.py'],controls,'esolangs.org/w/index.php?title=Poy&oldid=170363')
