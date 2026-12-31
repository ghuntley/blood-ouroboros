from teamesof import literal
def aergia(s):
 return literal(s).replace(chr(96),r'\x60')
def siacb(s):
 assert s.endswith('\n') and chr(96) not in s
 return chr(96)+s[:-1]+chr(96)+'t\n'
wrap={'siacb':siacb,'aergia':aergia}
labels={'siacb':['siacB','zoomlogo/siacB-abandoned']}
def register(reg):
 reg('siacb','python',['-B','/tools/teamesoj/main.py'],[('6×7t','42\n'),('`abc`.tt','abc\nabc\n'),('`ab``cd`+t','abcd\n')],'github.com/zoomlogo/siacB-abandoned/tree/9d46355ee322e4f495d910f0db9f34c232d6fd97')
