from collections import Counter
D='__INSERT_TABLE__'
digits='0123456789abcdefX'
def table(s,n):return 'P'+'P'.join(s)
def pljic(s):
 assert s.isascii()
 specials=''.join(c for c,_ in Counter(s.replace(D,'')).most_common() if c not in digits)
 vals=digits+specials[:18]
 regs=dict(zip(vals,digits+'ghijklmnopqrstuvwy'))
 init=''.join(('+'+idx)*ord(c) for c,idx in regs.items())
 code=['+',init];z=0
 for i,segment in enumerate(s.split(D)):
  if i:code.append(D)
  for c in segment:
   if c in regs:code.append('P'+regs[c])
   else:
    code.extend(('+z'*((ord(c)-z)%256),'Pz'));z=ord(c)
 return ''.join(code)+'!!\n'
def ahk(s):
 a,b=(s.replace(chr(34),chr(96)+chr(34))).split(D)
 body='"'+D+'"'
 for c in digits:body='StrReplace('+body+', "'+c+'", "P'+c+'")'
 return 'FileAppend("'+a+'" . '+body+' . "'+b+'", "*")\n'
def sim(s):return 'procedure main is begin '+s+' end'
def balsa(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return sim('print "'+s[:-1]+'"')
wrap={'plj56041':pljic,'bal56041':balsa}
def install(w):w['ahk']=ahk
labels={'plj56041':['Pljic++!','Byte registers and dynamic labels / CPython WASI']}
controls={'plj56041':[('+'+'+0'*65+'P0!!','A'),('+'+'+a'*321+'PaPA!!','AA'),('+L0P1!!--'+'+1'*66+'J0','B')]}
bad={'plj56041':'+P?'}
labels['bal56041']=['BALSA','Sequential print simulation and procedure calls / CPython WASI']
controls['bal56041']=[(sim('print 6 * 7'),'42\n'),('procedure p is begin print "hi" end '+sim('p(); p()'),'hi\nhi\n'),(sim('if 3 > 5 then print 8 else print 9 end'),'9\n')]
bad['bal56041']=sim('absent()')
def register(reg):
 reg('bal56041','python',['-B','/tools/sun56041c/balsa.py','bal56041'],controls['bal56041'],'apt.cs.manchester.ac.uk/ftp/pub/apt/balsa/attic/3.3/balsa-manual-3.3.pdf#page=44')
 reg('plj56041','python',['-B','/tools/sun56041c/guest.py','plj56041'],controls['plj56041'],'esolangs.org/w/index.php?title=Pljic%2B%2B!&oldid=158213')
