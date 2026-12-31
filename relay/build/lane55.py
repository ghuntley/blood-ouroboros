D='__INSERT_TABLE__'
class Program(str):pass
TABLE=tuple(str(i)+'#' for i in range(256))
def encode(s):
 return ''.join(TABLE[i] for i in s.encode())
def kavod(s):
 x=Program(D.join(map(encode,s.split(D)))+'\n')
 x.target=s
 return x
def kimchi(x):
 import rubyphi
 src=rubyphi.kimchi(x.target)
 assert src.startswith('print ') and src.endswith('\n')
 return "print ("+src[6:-1]+r").replace(/[\s\S]/g,c=>c.charCodeAt(0)+`\u0023`)+`10\u0023`"+'\n'
wrap={'kavod':kavod}
labels={'kavod':['kavod','Original Kavod interpreter / QuickJS']}
def register(reg):
 reg('kavod','qjs',['--std','--script','/tools/lane55.js'],[('40 2+#','*'),('65>1+#<#','BA'),('65 2}2{#','A'),('3 1-2?65+#','A'),('65 6. 66#','A'),('1~66 0}0~#','B')],'github.com/ConorOBrien-Foxx/kavod/tree/2a799038722435bcc0395b4188edf22e44812b73')
