D='__INSERT_TABLE__'
def trans(s,f):
 return D.join(x.translate({i:f(i) for i in range(128)}) for x in s.split(D))
def swap(i):return i^24 if i&64 and i&24 in (8,16) else i
def rosa(s):
 assert s.isascii() and s.isprintable()
 n=ord(s[0]);bit=n&-n
 assert n>bit
 return f'\\d{bit} INPUT OUTPUT\n\\d{n-bit} OUTPUT\nINPUT INPUT OUTPUT\n\n'+s[1:]
grid='vD @\n ;  \nv]--{\n    ]:K\n>   ^'.replace(' @','  @')
def square(s):
 return grid+'\n\n'+trans(s,lambda i:i+2)
L='LAMBDA';A='APPLY';Z='ZERO'
def v(n):return 'ONEMORETHAN'*n+Z
# lambda input. lambda cons. lambda nil. input (lambda x. lambda r. cons (lambda f. lambda z. f (x f z)) r) nil
succ=L+L+A+v(1)+A+A+v(3)+v(1)+v(0)
def flist(expr):return L*3+A+A+v(2)+L*2+A+A+v(3)+expr+v(0)+v(0)
def nora(s):return flist(succ)+'\n\n'+trans(s,lambda i:i-1)
patrol='(A)!, (B)!, (C)!, (D)!, (E)!, (F)!, (G)!\n3, 1, 4'
def fred(s):return patrol+'\n\n'+trans(s,swap)
def betul(*inst):
 def num(n):return ' '.join(['Tak Betul' if n<0 else 'Betul']*abs(n))
 def op(t):
  if type(t)==int:return num(t)+'!'
  n,*args=t
  return num(n)+': '+', '.join(map(num,args))+'.'
 return '\n'.join(map(op,inst))
dec=betul((5,1),4,12,(2,9,0),9,(7,1,1),8,(1,2),9,11,3)
def bet(s):return dec+'\n\n'+trans(s,lambda i:i-1)
wrap={'betul25':bet,'fredy25':fred,'nora25':nora,'square25':square,'rosa25':rosa}
def encode(d,n):
 return trans(d,{'betul25':lambda i:swap(i+1)-1,'fredy25':lambda i:swap(i+1),'nora25':lambda i:i+1,'square25':lambda i:i+2,'rosa25':lambda i:i}[n])
labels={'betul25':['Betul Betul BetulLang','Stack, branching and arithmetic tape / CPython WASI'],'fredy25':["Finites at Fredy's",'Patrol schedules and controlled swaps / CPython WASI'],'nora25':["Real Fast Nora\'s Hair Salon 3: Shear Disaster Download",'De Bruijn calculus, Church lists and numerals / CPython WASI'],'square25':['TheSquare','Single task 2D movement, displays and keyboard / CPython WASI'],'rosa25':['Rosa Parks','Synchronous bus networks, bit operators and ASCII devices / CPython WASI']}
refs=['Betul_Betul_BetulLang&oldid=193071','Finites_at_Fredy%27s&oldid=90640','Real_Fast_Nora%27s_Hair_Salon_3:_Shear_Disaster_Download&oldid=139643','TheSquare&oldid=75632','Rosa_Parks&oldid=98728']
def register(reg):
 for n,r in zip(labels,refs):
  reg(n,'python',['-B','/tools/sun56025a/run.py',n],tests[n],'esolangs.org/w/index.php?title='+r)
tests={
 'betul25':[(betul((7,6,0),(7,7,3),8,3),'42'),(betul((7,2,0),8,12,3),'22'),(betul((7,3,0),8,(2,5,1),3,(7,4,0),8,3),'4'),(bet('Sue'),'Sue')],
 'fredy25':[(fred('AHP'),'AHP'),('(A)!, (B)!, (C)!, (D)!, (E)!, (F)!, (G)!\n7, 1, 6\n\nABa','BAb'),('(A)!, (B)!, (C)!, (D)!, (E)!, (F)!, (G)!, K\n7, 8, 5\n5, 8, 6\n\nAB','BD')],
 'nora25':[(nora('AZ!'),'AZ!'),(flist(L+L+A+A+v(3)+v(1)+A+A+v(3)+v(1)+v(0))+'\n\n !','@B'),(A+L+v(0)+L+v(0)+'\n\nabc','abc')],
 'square25':[(square('Hi!'),'Hi!'),(grid.replace('--','- ')+ '\n\nZ','Y'),(grid.replace('--','++')+'\n\nAB','CD')],
 'rosa25':[('"A" 0\n"B" 1\n0 OUTPUT','AB'),('\\d32 OUTPUT\n"A" OUTPUT','a'),('"!" SHIFTL\nSHIFTL OUTPUT','B'),(rosa('Hello'),'Hello')]}
bad={'betul25':betul(9),'fredy25':'(A),B!,C!\n1,2,1','nora25':L+v(1),'square25':'v?\n>?','rosa25':'"A" OUTPUT OUTPUT'}
