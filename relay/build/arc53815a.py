import spr52059a as old
D='__INSERT_TABLE__'
def emit(v):
 return '0m'+str(v//16)+'a4m4m'+('9a' if v%16>9 else '')+str(v%16-9*(v%16>9))+'a1o'
def code(s):
 return s.translate({i:(str(i-48)+'f' if 48<=i<=57 else '0v1o' if i==61 else '1v1o' if i==119 else emit(i)) for i in range(128)})
head=emit(61)[:-2]+'2x0v'+emit(119)[:-2]+'2x1v'+''.join('1x'+str(i)+'f'+emit(i+48)+'0x' for i in range(10))
def naz(s):return head+D.join(map(code,s.split(D)))+'\n'
def table(d):return code(old.rcode(d))
def mms(s):
 a,b=s[:-1].split(D)
 text='$(DATA)'
 for i,c in enumerate(old.alphabet):text='$(SUBST '+c+','+chr(65+i)+','+text+')'
 for i,c in enumerate(old.alphabet):text='$(SUBST '+chr(65+i)+','+table(c)+','+text+')'
 return 'DATA = '+D+'\nshow :\n    @ WRITE SYS$OUTPUT "'+a+text+b+'"\n'
wrap={'naz15':naz}
prior={'mm520':mms}
labels={'naz15':['Naz','Register machine, functions and variables / C WASI']}
def register(reg):
 reg('naz15','arc53815a',[],[('9a8m1o','H'),('9a7m2a1o\n1x1f1a1o\n1f1f1f1f','ABCDE'),('9a9m9a2x1v\n1x2f3x1v1l\n1x1f1a1o2f\n9s9s8s\n3x1v1l','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),('8a4m9p2o','55')],'esolangs.org/w/index.php?title=Naz&oldid=177901')
