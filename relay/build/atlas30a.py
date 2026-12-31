def encode(s):
 assert s.endswith('\n') and '\r' not in s
 return ''.join("print, '"+line.replace("'","''")+"', format='(A)'\n" for line in s[:-1].split('\n'))
wrap={'idl':encode}
labels={'idl':['IDL','Interactive Data Language scalar and string-array subset / CPython WASI']}
controls=[("items=['one','two']\nprint, strupcase(strjoin(items,':'))\n","ONE:TWO\n"),("s='XY abcd'\nPRINT, strmid(s,3,2+1) + '!'\n","abc!\n"),("print,strlen('abcdef')*7,format='(I0)'","42\n"),(encode("x'y\\z\n\n"),"x'y\\z\n\n")]
def register(reg):
 reg('idl','python',['-B','/tools/atlas30a.py'],controls,'www.nv5geospatialsoftware.com/portals/0/pdfs/idl/refguide.pdf')
