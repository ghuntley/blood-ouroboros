import json
def encode(s):
    assert s.isascii()
    return 'use std, array\nprintf "%s" '+json.dumps(s)+'\n'
wrap={'argile':encode}
labels={'argile':['Argile','Argile standard I/O, array and arithmetic subset / CPython WASI']}
controls=[('use std, array\nlet a = 42\nprintf "%d" (a + 9)','51'),('use std, array\nlet x = @["Hi" "World"]\nprintf "%s" x[1]','World'),('use std\nlet a = 7\nlet b = 3\nprintf "%d" (a * b)','21'),(encode('100%\n"Z"\\'),'100%\n"Z"\\')]
bad='use std\nprintf "%d" missing'
def register(reg):
    reg('argile','python',['-B','/tools/spire48620d.py'],controls,'rosettacode.org/wiki/Category:Argile')
