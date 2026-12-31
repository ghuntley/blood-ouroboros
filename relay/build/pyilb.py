from json import dumps
def lichen(s):
 assert s.endswith('\n')
 t=s[:-1];tail='';bindings=''
 if '\\\\' in t:
  bindings='bs1 = '+dumps(chr(92))+'\n'
  for i in range(1,11):
   n=2**i
   if chr(92)*n not in t:break
   bindings+=f'bs{n} = bs{n//2} + bs{n//2}\n'
  for n in [1024,256,64,16,4,1]:
   val=chr(92)*n;key='~li'+str(n)+'Z'
   if val in t:
    assert key not in t
    t=t.replace(val,key)
    tail+=f'.replace("{key}",bs{n})'
 return bindings+'print('+dumps(t,ensure_ascii=False)+tail+')\n'
def kannlipi(s):
 assert s.endswith('\n')
 return 'ಮುದ್ರಿಸು('+dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'lichen':lichen,'kannlipi':kannlipi}
labels={'lichen':['Lichen','nicholasisreallycool/lichen_lang'],'kannlipi':['KannLipi','SubramanyaKS/kannlipi']}
def register(reg):
 for n,f,t in [('lichen','l','fn twice(a) {\n return a + a\n}\nprint(twice(21))'),('kannlipi','k','ಇರಲಿ ಅಂಕ = ೬; ಮುದ್ರಿಸು(ಅಂಕ * ೭);')]:
  reg(n,'python',['-B','/tools/pyilb/'+f+'.py'],[(t,'42\n'),(wrap[n]('seven\n'),'seven\n')],'github.com/'+labels[n][1])
