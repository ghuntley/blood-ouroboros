def slate(s):
    esc={i:'\\x%02x'%i for i in [*range(32),*range(127,256)]}
    esc.update({39:"\\'",92:"\\\\",10:"\\n",13:"\\r",9:"\\t"})
    return "Console writer nextPutAll: '"+s.encode().decode('latin1').translate(esc)+"'.\n"
wrap={'slate':slate}
labels={'slate':['Slate','Slate Console and ASCIIString message subset / CPython WASI']}
controls=[
("Console writer nextPutAll: 'abCd' capitalized reversed.\n","dCbA"),
("Console writer nextPutAll: ('hello' ; 'ate' reversed) toSwapCase.\n","HELLOETA"),
("Console writer nextPutAll: ('abcdef' copyFrom: 1 to: 3) reversed.\n","dcb"),
("Console writer nextPutAll: 'xy' toUppercase. Console writer nextPutAll: 'Z' toLowercase.\n","XYz"),
(slate('A\\B\t"λ\'\n'),'A\\B\t"λ\'\n')]
def register(reg):
    reg('slate','python',['-B','/tools/atlas11b/main.py'],controls,'github.com/briantrice/slate-language/tree/cc65a4fa073e27310d926cf2aa02d2cfe3efb036')
