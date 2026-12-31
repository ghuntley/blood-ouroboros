def encode(s):
    assert s and s[0] not in '()+*/-|=&' and '&' not in s
    return '('+s+'&)*='
wrap={'parsethissic':encode}
labels={'parsethissic':['Parse this sic','PTS word stack and circular indexing subset / CPython WASI']}
controls=[('((blue&))**=','blueblue'),('((times&3&4&))*=','C'),('(key&cat&fish&)(key&)*=','catfish'),('((ditto&test&test&))*=','test'),('((1&&))*=','((1&&))*='),(encode('XY)*=\n'),'XY)*=\n')]
bad=['(word&','(word)','((x&y&z&four&))*=']
def register(reg):
    reg('parsethissic','python',['-B','/tools/spire48617a/pts.py'],controls,'esolangs.org/w/index.php?title=Parse_this_sic&oldid=144320')
