import json
def encode(s):
    assert s.isascii()
    return 'program transport { string data; data = '+json.dumps(s)+'; printf("%s",data); }\n'
wrap={'openvera':encode}
labels={'openvera':['OpenVera','Sequential testbench interpreter / CPython WASI']}
controls=[
 ('program example { integer x; x=3; repeat(3) { x=x*2; } printf("%0d",x); }','24'),
 ('program t { string a; a="pass"; if (6*7 == 42) { printf("%s",a); } else { printf("fail"); } }','pass'),
 ('program convert { integer n; n=15; printf("%0x %0b",n,n); }','f 1111'),
 (encode('quote " 50% \\ test\n'),'quote " 50% \\ test\n')]
reject='program missing { y = 42; }'
def register(reg):reg('openvera','python',['-B','/tools/nova19b/vera.py'],controls,'users.ece.utexas.edu/~patt/10s.382N/handouts/vcs.pdf')
