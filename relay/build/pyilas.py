import re
def krust(s):
 assert s.endswith('\n')
 parts=re.split('([a-zA-Z0-9_]{15,})',s[:-1])
 args=['"'+p+'"' if i%2 else '(bytes_to_string,(hex_to_bytes,"'+p.encode().hex()+'"))' for i,p in enumerate(parts)]
 body=args[0] if len(args)==1 else '(str_concat,'+','.join(args)+')'
 return '(print,'+body+')\n'
wrap={'krust':krust}
labels={'krust':['Krust','krustlang/krust']}
def register(reg):
 reg('krust','python',['-B','/tools/pyilas/run.py'],[('(print,(*,6,7))\n','42\n'),(krust('MiX Ed\nTest_long_long_long\n'),'MiX Ed\nTest_long_long_long\n')],'github.com/krustlang/krust')
