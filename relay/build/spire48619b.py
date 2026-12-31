def encode(s):
    assert s.isascii()
    return 'pr "'+s.replace('\\','\\\\').replace('"','\\"')+'";\n'
wrap={'sabdt19':encode}
labels={'sabdt19':['Sabdt','String, regular expression and flow interpreter / CPython WASI']}
controls=[
 ('0:"abcd"; wh(0!=""){pr 0.r(".$");0:0.rdel(".$");}','dcba'),
 ('1:"red"; if(1="red"){pr 1+"!";}el{pr "other";}','red!'),
 ('pr "Hello123".r("([0-9]+)");','123'),
 (encode('Hi "x"\\sample\n'),'Hi "x"\\sample\n')]
reject='0:"abc";pr 1;'
def register(reg):reg('sabdt19','python',['-B','/tools/spire48619b/sab.py'],controls,'esolangs.org/wiki/Sabdt')
