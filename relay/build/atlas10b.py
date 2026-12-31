import json
def tela(s):
 assert s.isascii()
 return 'data='+json.dumps(s)+'; printf("%s",data);\n'
wrap={'tela':tela}
labels={'tela':['TeLa','Independent TeLa numeric vector subset / CPython WASI']}
def register(reg):
 reg('tela','python',['-B','/tools/atlas10b/tela.py'],[
 ('v=1:6; printf("%d",sum(2*v));','42'),
 ('a=#(3,5,7); b=a^2; printf("%d %d",b[2],length(b));','25 3'),
 ('a=1:2:9; printf("%d",prod(a[2:4]));','105'),
 ('x=#(2,3); y=#(5,7); printf("%d",sum(x*y));','31'),
 (tela('a"b\nc\\d\n'),'a"b\nc\\d\n')],'space.fmi.fi/~pjanhune/tela/doc/telahelp-5.html')
