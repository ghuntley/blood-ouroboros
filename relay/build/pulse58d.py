import json
def program(body):
    return 'void relay() {\nout-header default\n'+body+'\n}\n'
def encode(s):
    assert s.isascii()
    return program('char *message = '+json.dumps(s)+';\np-out message')
wrap={'vely':encode}
labels={'vely':['Vely','Vely response body and string capture subset / CPython WASI']}
controls=[
 (program('long long n = 6 * 7;\npf-out "%lld", n'),'42'),
 (program('char *name = "Ada";\nwrite-string define msg\np-out "Hi "\np-out name\nend-write-string\np-out msg\np-out msg'),'Hi AdaHi Ada'),
 (program('long long number = 3;\nwrite-string define total\npf-out "%lld", number + 4\nend-write-string\np-out total'),'7'),
 (encode('a\\b"\n'),'a\\b"\n')]
def register(reg):
    reg('vely','python',['-B','/tools/pulse58d/vely.py'],controls,'pldb.io/concepts/vely.html')
