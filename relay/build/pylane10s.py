def swizzle(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 parts=s[:-1].split('"')
 return ' '.join(str(10 if i==len(parts)-1 else 34)+' "'+p.replace('%','%%')+'%c" P;;' for i,p in enumerate(parts))+'\n'
wrap={'swizzle':swizzle}
labels={'swizzle':['swizzle','Original Swizzle stack interpreter on CPython WASI']}
def register(reg):
 reg('swizzle','python',['-B','/tools/pylane10s/run.py'],[
 ('{F 7 *} 10 6 F "%d%c" P;;;\n','42\n'),
 ('1=i (i 4 <? i "%d" P;; i++; @) 10 "%c" P;;\n','123\n'),
 ('(2 3 >? "yes" P; : "no" P;)\n','no'),
 (swizzle('A "B" %c\n'),'A "B" %c\n')],'github.com/rswier/swizzle/tree/34e68ea049116f1b8960db09d996cbcd1b286474')
