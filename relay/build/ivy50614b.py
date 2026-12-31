D='__INSERT_TABLE__'
def pack(s):
 return ''.join('PNT '+str(int.from_bytes(s[i:i+96].encode(),'big'))+'\n' for i in range(0,len(s),96))
def emit(s):
 assert s.isascii() and '\0' not in s
 return D.join(map(pack,s.split(D)))
controls=[('SET 65\nWHILE 68-int > 0\nPNT int\nSET int+1\nEND','ABC'),('PNT (60+5)*256+66','AB'),('SET 10\nIF int%2 = 0\nPNT 89\nELSE\nPNT 78\nEND','Y'),(pack('One integer!'),'One integer!')]
negative='PNT 4/0'
labels={'oneinteger14':['1nteger','Independent subset interpreter / CPython WASI']}
wrap={'oneinteger14':emit}
def register(reg):reg('oneinteger14','python',['-B','/tools/ivy50614b/main.py'],controls,'esolangs.org/w/index.php?title=1nteger&oldid=180816')
