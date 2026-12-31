from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def table(s):return s.translate({ord(c):enc(c) for c in set(s)})
def emit(s):
 t=Program(prefix+D.join(map(table,s.split(D)))+suffix);t.raw=s
 return t
def parent(s):
 a,b=s.raw.split(D)
 quote=form[form.index('X')-1]
 def q(z):return quote+z.replace(chr(92),chr(92)*2).replace(quote,chr(92)+quote).replace('\n',r'\n')+quote
 def repl(k,v):return '.split('+q(k)+').join('+q(v)+')'
 chars=abc+''.join(c for c,_ in Counter(a+b).most_common() if c not in abc)
 reserved=set(''.join(enc(c) for c in chars))
 keys=[c for c in 'ghijklmnopqrstuvwxyzBCDEFGHIKLMNOPRSTUWY ,.;<[]()=^|*' if c not in reserved]
 marks=iter(keys+['>'+k for k in keys]+[':'+k for k in keys]+['?'+k for k in keys])
 codes={k:k for k in abc if k not in reserved}
 codes.update({c:next(marks) for c in chars if c not in codes})
 def pack(v):return v.translate(str.maketrans(codes))
 d=q(D)+''.join(repl(k,codes[k]) for k in abc if codes[k]!=k)
 swaps=''.join(repl(codes[c],enc(c)) for c in reversed(chars))
 body='('+q(pack(a))+'+'+d+'+'+q(pack(b))+')'+swaps
 return form.replace(quote+'X'+quote,q(prefix)+'+'+body+'+'+q(suffix[:-1]))
prefix=''
suffix='\n'
def enc(c):
 assert 0<ord(c)<128
 return 'ree'+format(ord(c),'b').translate(str.maketrans('01','eE'))+' '
cases=[('rEeEeeeeeEreeerEEEEEreeerEEEEereeere','ABA'),('REeEeeeeeEReeeReeERe','A\n'),('reeEeeEeee reeEEeeEeE rEeEEeEEee reee reee reeEEeEEEE reeeEeEEee reeeEeeeee reeEeEeEEE reeEEeEEEE reeEEEeeEe reee reeEEeeEee reeeEeeeeE','Hello, World!'),('REeEeeeeeE rEeEeeeeEe Reee reee Reee','ABA'),('reeEeEe reeEeeeee','\n '),(emit('4+5'),'4+5')]
bad=[b'reee',b'reeX',b'rE']
def parent(s):
 import teamjsb,json,string
 def repl(expr,x,y):return 'llReplaceSubString('+expr+','+json.dumps(x)+','+json.dumps(y)+',0)'
 expr=json.dumps(D)
 for x in 'e'+abc.replace('e',''):expr=repl(expr,x,enc(x))
 def static(z,end=''):
  source=z.replace(chr(92)*64,chr(0))
  keys=[c for c in (string.ascii_letters+string.digits+'!%') if c not in 'reE']
  marks=iter(keys+['~'+k for k in keys])
  codes={k:next(marks) for k,n in Counter(source).most_common()}
  t=json.dumps(source.translate(str.maketrans(codes))+end)
  for k,v in reversed(codes.items()):
   t=repl(t,v,enc(k) if k!=chr(0) else enc(chr(92))*64)
  return t
 a,b=s.raw.split(D)
 return teamjsb.lsl(D).replace(json.dumps(D),static(a)+'+'+expr+'+'+static(b,'\n'))

form='say "X"\n'
wrap={'peper00':emit}
labels={'peper00':['Pepe','Binary operands and stack reads from greeting subset / C WASI']}
def register(reg):
 reg('peper00','sky58000b',[],cases,'esolangs.org/wiki/Pepe')
