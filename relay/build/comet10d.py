import re
def encode(s):
    toks=[chr(96)+'"'+chr(96) if t=='"' else '"'+t+'"' for t in re.findall('[^"]+|"',s)]
    if len(toks)<=64:
        return 'ouo '+','.join(toks)+' >>'
    def emit(items):
        if len(items)<=64:
            return ' '.join([f'fwun p{i}() [: {item} :]' for i,item in enumerate(items)]+[f'p{i}()' for i in range(len(items))])
        return emit([emit(items[i:i+64]) for i in range(0,len(items),64)])
    stmts=['ouo '+','.join(toks[i:i+64])+' >>' for i in range(0,len(toks),64)]
    return f'fwun r() [: {emit(stmts)} :] r()'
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
