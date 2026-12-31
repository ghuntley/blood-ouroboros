import json
def encode(s):
    assert s.isascii()
    return '{main[]:\nprint-'+json.dumps(s)+'\n}\n'
wrap={'fumble':encode}
labels={'fumble':['Fumble','Fumble functions, locals and data stack subset / CPython WASI']}
controls=[
 ('{main[]:\n[n]\nset-n-7\nmult-n-6\npo-n\nprint-n\n}','42'),
 ('{sq[args:x]:\nmult-x-x\n}\n{main[]:\n[y]\nsq-8\npo-y\ninc-y\nprint-y\n}','65'),
 ('{main[]:\n[x]\ncmp-!5-2\npo-x\nprint-x\nprint-"-"\nadd-!1-5\npo-x\nprint-x\n}','0-4'),
 (encode('\\-"abc"\n'),'\\-"abc"\n')]
def register(reg):
    reg('fumble','python',['-B','/tools/comet58c/fumble.py'],controls,'esolangs.org/w/index.php?title=Fumble&oldid=85632')
