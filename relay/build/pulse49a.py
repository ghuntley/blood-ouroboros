def encode(s):
    assert not set(s).intersection(',\r\n')
    return 'c,x,'+s+',v,x'
wrap={'taildot':encode}
labels={'taildot':['TailDot','Original six-register word interpreter / Python WASI']}
controls=[
('a,a,3,v,a,s,a,1,e,a,0,15,j,4','321'),
('a,b,7,m,b,3,d,b,7,o,b,v,b','9'),
('c,z,yes,e,z,yes,11,c,z,no,v,z','yes'),
('c,x,abc,v,x,c,y,def,v,y','abcdef'),
(encode('Simple 012!'),'Simple 012!')]
negative='a,x,5,v,x'
def register(reg):reg('taildot','python',['-B','/tools/pulse49a.py'],controls,'esolangs.org/w/index.php?title=TailDot&oldid=109661')
