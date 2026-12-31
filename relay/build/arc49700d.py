import json
def emit(s):
    return '#text.doc\ns='+json.dumps(s)+'\nj=0\n#text.xls\nOutput[j]=s.getbyte(j)\nj=j<s.bytesize ? j+1 : j\n'
bad=[b'x=1\nOutput[0]=x',b'Output[-1]=43']
cases=[('#a.doc\nx=0\n#a.xls\nOutput[x]=x<10 ? x+65 : nil\nx=x<10 ? x+1 : x\n','ABCDEFGHIJ'),(emit('XY').replace('s="XY"','s="AB"').replace('s.getbyte(j)','j<2 ? s.getbyte(j)+2 : s.getbyte(j)'),'CD'),(emit('abcd').replace('s.getbyte(j)','j<4 ? s.getbyte(3-j) : s.getbyte(j)'),'dcba'),(emit('hi\n'),'hi\n')]

wrap={'excela':emit}
labels={'excela':['Excela','Excela byte output and fixed-point Ruby assignment subset / CPython WASI']}
def register(reg):
    reg('excela','python',['-B','/tools/arc49700d/main.py'],cases,'esolangs.org/wiki/Excela')
