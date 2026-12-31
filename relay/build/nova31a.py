def encode(s):
 assert s.isascii() and '\0' not in s
 t=s.translate({34:'\\q',92:'\\\\',10:'\\n',13:'\\r',9:'\\t'})
 return 'use t3x: t; emit(s) t.write(t3x.sysout,s,t.memscan(s,0,2147483647)); do emit("'+t+'"); end \n'
labels={'t3x':['T3X','T3X/0 procedural and byte vector subset / CPython WASI']}
wrap={'t3x':encode}
def register(reg):
 reg('t3x','python',['-B','/tools/nova31a/t3x.py'],[
 ('use t3x:t; do var i; for (i=1,4) t.write(1,"ABC",i); end','AABABC'),
 ('use t3x:t; inc(n) return n+1; do var i; i:=3; while(i) do t.write(t3x.sysout,"xyz",inc(i-1)); i:=i-1; end end','xyzxyx'),
 ('use t3x:t; emit(s) t.write(1,s,t.memscan(s,58,100)); do emit("kit:lang"); end','kit'),
 ('use t3x:t; do var i; for(i=4,0,%1) t.write(1,"abcd",i); end','abcdabcaba'),
 (encode('a"\\b\n42\tX'),'a"\\b\n42\tX')],
 't3x.org/t3x/0/t3xref.html')
