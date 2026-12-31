import json,atlas01a
D='__INSERT_TABLE__'
class Frame(str):pass
def link(s,out):
 p=Frame(out)
 p.origin=getattr(s,'origin',s)
 return p
def exclamation22(s):
 assert s.endswith('\n') and s.isascii()
 return 'Print '+json.dumps(s[:-1]).replace('(',r'\u0028').replace(')',r'\u0029').replace(chr(96),r'\u0060')+' and a newline'
def aoa22(s):
 assert ')' not in s and '\n' not in s
 return '10 PRINT ('+s+')'
def pro(c):return '@'+c+'>.'
def ai22(s):
 assert chr(96) not in s and '\n' not in s
 return link(s,'`'+D.join(encode(z,pro) for z in s.split(D))+'!')
def aico(c):return "%64 %"+str(ord(c)).zfill(3)+" %62 %46 "
def count22(s):
 return link(s,"%96 "+D.join(encode(z,aico) for z in s.origin.split(D))+"%33 ")
# Initialize once, then invoke the output functions repeatedly.
literals=list('0123456789')+['%64 %',' %62 %46 ','%96 ','%33 ']
header=';\n'+''.join(chr(65+i)+chr(97+i)+'"\n' for i in range(len(literals)))+';\n'+''.join(chr(97+i)+','.join(map(str,s.encode()))+',' for i,s in enumerate(literals))
def digits(x):return ''.join(chr(65+int(a)) for a in str(x).zfill(3))
def seq(c):return 'K'+digits(ord(c))+'L'
def encode(s,fn):return s.translate({i:fn(chr(i)) for i in range(128)})
def ninety6(s):
 text=s.origin
 return link(s,header+'M'+D.join(encode(z,seq) for z in text.split(D))+'N')
def lus(c):return '}'+str(ord(c))+';'
def lusaste(s):
 return link(s,D.join(encode(z,lus) for z in s.split(D)))
def elvm(s):
 if not hasattr(s,'origin'):return atlas01a.emit(s)
 def quote(z):return z.translate({i:'\\x%02x'%i for i in [*range(32),34,92,127]})
 # Avoid quote and escape amplification in upstream language strings.
 aliases=dict(zip('"\\'+chr(39)+'$','DGYK'))
 assert all(v not in s.origin for v in aliases.values())
 reverse={v:k for k,v in aliases.items()}
 terms=['head:\n.string "'+quote(encode(header+'M',lus))+'"','body:\n.string "'+quote(s.origin.translate(str.maketrans(aliases)))+'"','map:']
 terms.append('.string "'+''.join(str(ord(c)) for i in range(128) for c in seq(reverse.get(chr(i),chr(i))))+'"')
 return '.data\n'+'\n'.join(terms)+"""
.text
main:
mov A, body
mov B, head
write:
load C, B
jeq again, C, 0
putc C
add B, 1
jmp write
again:
load C, A
jeq done, C, 0
add A, 1
add C, C
mov B, C
add C, C
add C, C
add C, B
add C, map
mov B, C
add C, 10
cycle:
putc 125
load D, B
putc D
add B, 1
load D, B
putc D
putc 59
add B, 1
jlt cycle, B, C
jmp again
done:
putc 125
putc 55
putc 56
putc 59
exit
"""
def table(s,k):
 assert not any(c in s for c in 'DGYK'), 'table alphabet changed'
 if k=='ai22':return encode(s,pro)
 if k=='count22':return encode(s,aico)
 if k=='ninety6':return encode(s,seq)
 if k=='lusaste':return encode(s,lambda c:encode(seq(c),lus))
 raise ValueError(k)
wrap={f.__name__:f for f in [lusaste,ninety6,count22,ai22,aoa22,exclamation22]}
labels={
 'lusaste':['G+*^n','Lusaste rack, register manipulation and user rules / WASI SDK 35'],
 'ninety6':['96','Array arithmetic, accumulator and function sections / WASI SDK 35'],
 'count22':['Countable','Indirect accumulators, finite loops and byte output / WASI SDK 35'],
 'ai22':['Pro ai esolang','One-row cyclic grid, FIFO and instruction replacement / WASI SDK 35'],
 'aoa22':['AoA','Protected straight-line arithmetic, storage and printing / CPython WASI'],
 'exclamation22':['!English','Integer expressions, counted loops, modulo tests and printing / CPython WASI']}
loop='Declare x as a integer\nFor 4 times, using the integer x:\n'
tests={
 'lusaste':[('@0}66;@0}65;*0*0','ABB'),('}66) }65;;','AB'),("}65' }66_#;;",'BA')],
 'ninety6':[('6:,7*$','42 '),('a72,105a"','Hi'),(';\nAa"\n;\na88AA','XX')],
 'count22':[('1+65 %a1','A'),('0+70 2+0 %aa2','F'),('*3<%72 %105>','HiHiHi')],
 'ai22':[('`@a>.!','a'),('`@b>@c>..!','bc'),('`@x><;;!','\n')],
 'aoa22':[('10 REMEMBER! [PRINTVAR] REMEMBER! [TIMES #] REMEMBER! [7] PLUS #6 TIMES #7 PRINTVAR','42'),('10 REMEMBER! [PRINTVAR] PLUS #10 PRINTVAR','10'),('10 REMEMBER! [PRINTVAR] REMEMBER! [DIVIDE #] PLUS #60 DIVIDE #10 PRINTVAR','6')],
 'exclamation22':[(loop+'  Print the value of x and a newline','1\n2\n3\n4\n'),(loop+'  If x modulo 2 is 0:\n    Print "even" and a newline','even\neven\n'),(loop+'  Declare z as a multiplication of x and x\n  Print the value of z and a newline','1\n4\n9\n16\n')]}
bad=dict(lusaste='*z',ninety6='?',count22='*2<%65',ai22='`.!',aoa22='10 PLUS #5 PRINTVAR',exclamation22='Print the value of y and a newline')
def register(reg):
 for k,(name,_) in labels.items():
  ref='esolangs.org/wiki/'+name.replace(' ','_').replace('+','%2B').replace('^','%5E')
  if k in ('aoa22','exclamation22'):reg(k,'python',['-B','/tools/arc49722a/'+k+'.py'],tests[k],ref)
  else:reg(k,'arc49722a',[k],tests[k],ref)
