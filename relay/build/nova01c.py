import json
def source(body,values=''):
    return 'class Relay\n'+values+'operations\npublic static Run: () ==> ()\nRun() == '+body+';\nend Relay\n'
def emit(s):
    assert s.isascii()
    return source('IO`print('+json.dumps(s)+')')
labels={'vdmpp':['VDM++','Independent static operation and expression subset / CPython WASI']}
wrap={'vdmpp':emit}
controls=[
(source('IO`println(let n = 6 in n * 7)'),'42\n'),
(source('IO`print(card (a union b))','values\na = {2,3}; b = {3,4};\n'),'3'),
(source('IO`print(if len "abc" = 3 then reverse "abc" else "x")'),'cba'),
(source('(IO`print(tl "xyz"); IO`println("-" ^ "ok"))'),'yz-ok\n'),
(emit('a"b\\c\nd\n'),'a"b\\c\nd\n')]
def register(reg):
    reg('vdmpp','python',['-B','/tools/nova01c.py'],controls,'github.com/nickbattle/vdmj/tree/fbe0730c9a3ff69d422b2861e65697fbdc2b79f0')
