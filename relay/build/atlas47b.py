def encode(s):
    assert s.isascii()
    escapes={10:'^',34:'~',**{ord(c):'", (char) '+str(ord(c))+', "' for c in '^~@\\'}}
    return '[ Main; print "'+s.translate(escapes)+'"; ];\n'
wrap={'inform6':encode}
labels={'inform6':['Inform 6','Local Inform 6 Main routine subset / CPython WASI']}
controls=[
 ('[ Main x; x = 7; print x * 3 + 1, "^"; ];','22\n'),
 ('[ Main y; y = 65; print (char) y, (char) (y + 1), "~"; new_line; ];','AB"\n'),
 ('[ Main; print 32767 + 1, " @@64@@94@@92"; ];','-32768 @^\\'),
 (encode('Hi! "^~@9\\\n'),'Hi! "^~@9\\\n')]
def register(reg):
    reg('inform6','python',['-B','/tools/atlas47b/inf.py'],controls,'inform-fiction.org/manual/html/s1.html')
