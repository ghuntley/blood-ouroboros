def emit(s):
 assert not any(c.isspace() for c in s)
 return 'jan x li jan '+s+'\ntoki! mi jan x\n'
wrap={'tplp':emit}
labels={'tplp':['Toki pona li pona','Questa, labels, variables, branching and output / CPython WASI']}
negative='jan Kesata li pakala e ni'
def register(reg):
 reg('tplp','python',['-B','/tools/arc49755b/main.py'],[
 ('jan x li jan abc\njan y pi jan x\ntoki! mi jan y\ntoki! mi jan x','abc'),
 ('jan x li nanpa luka\njan Kesata li jo jan x\njan Kesata jo jan pona\nsewi li anpa\nken sewi li nanpa luka la ma ni li ma yes\njan x li jan ike\nma yes\ntoki! mi jan x','5'),
 ('jan x li jan hi\njan Kesata jo jan ike\nma loop\ntoki! mi jan x\nken jan Kesata li ike la ma ni li ma stop\njan Kesata li pakala e ona\nma ni li ma loop\nma stop','hihi'),
 (emit('Ok'),'Ok')],'esolangs.org/wiki/Toki_pona_li_pona')
