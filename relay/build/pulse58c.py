import re
def encode(s):
    assert s.isascii()
    return ' '.join((str(ord(x))+' "%c" printf') if x[0] in '"\\\n\r\t' else '"'+x+'" print' for x in re.findall(r'[^"\\\n\r\t]+|.',s,re.S))+'\n'
wrap={'shale':encode}
labels={'shale':['Shale','Shale dynamic scopes, fragments, arithmetic and print / CPython WASI']}
controls=[
 ('n var n 6 = n 7 * println','42\n'),
 ('i var i 1 = { i 4 < } { i print i++ } while','123'),
 ('x var x 12 = x 10 > { x var x 5 = x print } { 0 print } if x println','512\n'),
 (encode('hello"\\\n'),'hello"\\\n')]
def register(reg):
    reg('shale','python',['-B','/tools/pulse58c/shale.py'],controls,'github.com/sharkshead/shale')
