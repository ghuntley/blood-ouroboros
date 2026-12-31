D='__INSERT_TABLE__'
def table(d):return d.translate({k:"'"+chr(k)+"/." for k in range(128)})
def encode(s):
 assert s.isascii() and s
 return "'"+s[0]+D.join(table(x) for x in s[1:].split(D))
controls=[('dlrow olleh..........','hello world'),('AB/.','AB'),('ab;. .'.replace(' ',''),'bba'),("ab/,",'b'),(encode('a"b/:,\n'),'a"b/:,\n')]
bad='..'
# registered
wrap={'mutstack23':encode}
labels={'mutstack23':['Mutating Stack Machine','Mutating Stack Machine queue and stack operations subset / CPython WASI']}
def register(reg):reg('mutstack23',"python",["-B","/tools/ivy50623c.py"],controls,'esolangs.org/w/index.php?title=Mutating_Stack_Machine&oldid=75710')
