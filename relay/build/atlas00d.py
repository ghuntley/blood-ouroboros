def encode(s):
    symbols='0123456789abcdefX'
    slot='__INSERT_TABLE__'
    pre='v'+''.join("['"+c+".]v*'"+c+"<" for c in symbols)+'^'
    def body(text):
        return ''.join(c if c in symbols else "'"+c+'.' for c in text)
    return pre+slot.join(map(body,s.split(slot)))+"'\n"
wrap={'mascarpone':encode}
labels={'mascarpone':['Mascarpone','captured operation interpreter / CPython WASI']}
controls=[("'A'B/..",'AB'),("v['a.]v*'q<^qq",'aa'),("'.:..",'..'),("v'.>'z/!",'z'),("v['b.]v*'b<^v[b]v*'q<^v['c.]v*'b<^bq",'cb')]
def register(reg):
    reg('mascarpone','python',['-B','/tools/atlas00d/mascarpone.py'],controls,'esolangs.org/w/index.php?title=Mascarpone&oldid=170834')
