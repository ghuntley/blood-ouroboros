rs,gs='\x1e','\x1d'
def encode(s):
 assert gs not in s and rs not in s
 key='@Q23@'
 while key in s:key+='@'
 target='"' if '"' in s else '\n'
 if target not in s:raise ValueError('source requires newline or double quote')
 return key+rs+target+gs+gs+s.replace(target,key)
controls=[('ab:Z;;ababx'.replace(':',rs).replace(';',gs),'ZZx'),('A:B:B:A;;ABA'.replace(':',rs).replace(';',gs),'BAB'),('11:1;1111111'.replace(':',rs).replace(';',gs),'1'),('a:z;;b:a;;bb'.replace(':',rs).replace(';',gs),'zz'),(encode('a"b\n'),'a"b\n')]
bad='Z'+gs+'oops'
# registered
wrap={'precognition':encode}
labels={'precognition':['Precognition','Precognition literal rewriting with reverse part order and round barriers subset / CPython WASI']}
def register(reg):reg('precognition',"python",["-B","/tools/arc49723b.py"],controls,'esolangs.org/w/index.php?title=Precognition&oldid=182746')
