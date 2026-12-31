import re
def encode(s):
    return 'ouo '+','.join(chr(96)+'"'+chr(96) if t=='"' else '"'+t+'"' for t in re.findall('[^"]+|"',s))+' >>'
wrap={'uwucute':encode}
labels={'uwucute':['UwU: A cute esolang','PhoenixHO-dev/UwU C++ bytecode interpreter / WASI']}
negative='ouo ( >>'
def register(reg):
    reg('uwucute','comet10d',[],[
        ('ouo "Hewwo Wowwd!" >>','Hewwo Wowwd!'),
        ('uwu n := 6 ouo n * 7 >>','42'),
        ('uwu n := 3 untiw n = 0 [: ouo n >> n := n - 1 :]','321'),
        (encode('a"b\\c\nx'),'a"b\\c\nx')
    ],'github.com/PhoenixHO-dev/UwU/tree/eec4f5e6bf0d8f9c2dee9d8a7d7ecfe85a138c71')
