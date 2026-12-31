def encode(s):
 assert s
 return '"47"*"6"+_!'.join('"'+part+'"[#!]' if part else "" for part in s.split('"'))
wrap={'voidlang':encode}
labels={'voidlang':['VoidLang','FIFO, arithmetic, stack and single-loop subset / CPython WASI']}
def register(reg):
 reg('voidlang','python',['-B','/tools/pulse24a.py'],[('"89"*_!"ello World!/"[!#]','Hello World!'),('"23"+!','5'),('"abc"$![#!]','3abc')],'esolangs.org/wiki/VoidLang')
