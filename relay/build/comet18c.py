import json
def emit(s):
    assert s.isascii()
    return 'dat '+json.dumps(s)+'\nout @00\nend\n'
wrap={'initlang':emit}
labels={'initlang':['Init','Local Init ROM and RAM machine / CPython WASI']}
def register(reg):
    reg('initlang','python',['-B','/tools/comet18c/run.py'],[
        ('ram $00 #0A\nmul $00 #06\nsub $00 #02\nout $00\nend','58'),
        ('ram $00 #03\nout $00\nsub $00 #01\nif_ $00\njmp #01\nend','321'),
        ('dat "hello"\ndat "a"\nram $04 @01\nout $04\nout @00\nend','ahello'),
        ('ram $03 #0A\nboo $03 xor #06\nout $03\nend','12'),
        (emit('hi; "x" \\\n2'),'hi; "x" \\\n2')],'esolangs.org/w/index.php?title=Init&oldid=92232')
