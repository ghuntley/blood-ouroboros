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
prefix='q\n'
suffix=' stp\nq\n'
tail='\n chr\n ldci 1\n lao 6\n csp         wrc\n'
def enc(c):
 return ''.join(' ldci '+str(v)+tail for v in c.encode())
def trial(text,width=1,ty='i'):
 return prefix+text+' ldci '+str(width)+'\n lao 6\n csp         wr'+ty+'\n'+suffix
cases=[(trial(' ldci 6\n ldci 7\n mpi\n'),'42'),(trial(' ldci 13\n ldci 24\n sbi\n',4),' -11'),(trial(' ldci 64\n ldci 1\n adi\n chr\n',1,'c'),'A'),(emit('λ!'),'λ!')]
bad=[trial(' adi\n').encode(),trial(' ldci 99\n',1,'c').encode(),b'q\n ldci 100\n']
regular=parent
def parent(s):
 x=regular(s)
 def tr(z):return z.replace('\n',r'\n')
 assert '@' not in x and '#' not in x
 return 'print(('+x[6:].replace(' ldci ','@').replace(tr(tail).replace(' ldci ','@'),'#')[:-3]+').split("#").join("'+tr(tail).replace(' ldci ','@')+'").split("@").join(" ldci "));\n'

form='print("X");\n'
wrap={'pascalp00':emit}
labels={'pascalp00':['P-code','P4 stack, integer arithmetic, character conversion and typed writes / C WASI']}
def register(reg):
 reg('pascalp00','sky58000c',[],cases,'raw.githubusercontent.com/samiam95124/Pascal-P4/master/source/pint.pas')
