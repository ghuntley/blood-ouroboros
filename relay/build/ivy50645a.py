D='__INSERT_TABLE__'
# Put an even number of rows in each section, so the next starts at left.
W=2048
class Layer(str):pass
def tag(s,y):
 p=Layer(y)
 p.grid=getattr(s,'grid',s)
 return p
def row(word,i):
 assert len(word)<=W
 return '#'+('v'+word[::-1].rjust(W)+'<' if i%2 else '>'+word.ljust(W)+'v')+'#\n'
def section(s):
 words=[]
 for i in range(0,len(s),1984):
    # Keep the string reversal local to each instruction, not each row.
    parts=s[i:i+1984].split('"')
    line=''
    for j,v in enumerate(parts):
        for ins in (['67*8-o'] if j else [])+(['0"'+v[::-1]+'"p'] if v else []):
            if len(line)+len(ins)>W:words.append(line);line=''
            line+=ins
    words.append(line)
 if len(words)%2:words.append('')
 return ''.join(row(w,i) for i,w in enumerate(words))
def merriment(s):
 assert '\n' not in s and '\r' not in s
 border='#'*(W+4)+'\n'
 a='{stdlib}\n'+border+'#'+' '*(W+2)+'#\n#v'+'='*(W+1)+'#\n'
 q=a+D.join(section(x) for x in s.split(D))+'#@'+' '*(W+1)+'#\n'+border
 return tag(q,q)
def bqa(s):
 import json
 return '{='+json.dumps(s,ensure_ascii=False)+'}F'
def digits(s):
 b=s.encode()
 return ''.join('17,'+str(len(b[i:i+255]))+','+','.join(map(str,b[i:i+255]))+',' for i in range(0,len(b),255))
def twenty(s):return tag(s,D.join(digits(x) for x in s.split(D))+'0')
def caps(s):
 assert s.upper()==s and "'" not in s and '\n' not in s
 return tag(s,"PUSH STRING '"+s+"'\nPRINT CHAR ALL\n")
def ask(s):
 assert s.endswith('\n') and s.upper()==s
 a=s[:-1].split('\n')
 return tag(s,'\n'.join('PRINT "'+t+'" ASK SWITCH INPUT ELSE GOTO '+str(i+2 if i+1<len(a) else 0) for i,t in enumerate(a)))
def prefix(s):return s.translate({i:'P'+chr(i) for i in range(128)})
def bgt(s):return tag(s,D.join(prefix(x) for x in s.split(D)))
def table(d,k):
 if k=='bqa45':return d
 y=section(d)
 if k=='merriment45':return y
 nums=digits(y)
 return prefix(nums) if k=='bgt45' else nums
def packed(text):
 import base64
 src=text.encode()
 out=bytearray()
 seen={}
 i=base=0
 def literals(start,end):
    while start<end:
        n=min(127,end-start)
        out.append(n);out.extend(src[start:start+n]);start+=n
 while i+7<=len(src):
    key=src[i:i+7]
    j=seen.get(key)
    if j is None or i-j<7:
        if j is None:seen[key]=i
        i+=1;continue
    n=7
    while n<min(i-j,127,len(src)-i) and src[j+n]==src[i+n]:n+=1
    literals(base,i)
    out.append(128+n)
    out.extend(j.to_bytes(4,'little'))
    seen[key]=i
    i+=n
    base=i
 literals(base,len(src))
 return base64.b64encode(out).decode()
def kolom(s):
 import teamjsmineehk
 if not isinstance(s,Layer):return teamjsmineehk.kolom(s)
 left,right=s.grid.split(D)
 def lit(x):return "dec.call('"+packed(x)+"')\n"
 head,tail=ask(caps(D+'0')).split(D)
 return ("""dec=lambda{|q|
v=q.unpack1('m')
i=0
u=''.b
while i<v.bytesize
k=v.getbyte(i)
i+=1
if k>=128
j=v.byteslice(i,4).unpack1('V')
i+=4
u<<u.byteslice(j,k-128)
else
u<<v.byteslice(i,k)
i+=k
end
end
u
}
"""+"a="+lit(left)+"b="+lit(right)+
 "d='"+D+"'\n"+
 '''t=d.scan(/.{1,1984}/).map{|v| '0'+34.chr+v.reverse+34.chr+'p'}
t<<'' if t.size.odd?
x=t.each_with_index.map{|v,i| (i.odd? ? '#v'+v.reverse.rjust(2048)+'<#' : '#>'+v.ljust(2048)+'v#')+10.chr}.join
u=[a,x,b].map{|q| q.bytes.each_slice(255).map{|r| '17,'+r.size.to_s+','+r.join(',')+','}.join}.join
'''+"h="+lit(head)+"z="+lit(tail)+
 r"""লেখো (h+u+z).gsub(/./m,'P\0')
""")
wrap=dict(bgt45=bgt,printask45=ask,allcaps45=caps,twentythree45=twenty,merriment45=merriment,bqa45=bqa)

def play(code,name=''):
 wall='#'*(len(code)+4)+'\n'
 return wall+'#'+name.ljust(len(code)+2)+'#\n#v'+'='*(len(code)+1)+'#\n#>'+code+'@#\n'+wall
def fizz():
 return '\n'.join(('Fizz' if i%3==0 else '')+('Buzz' if i%5==0 else '') or str(i) for i in range(1,101))
def bottles():
 def count(n):return (str(n) if n else 'No')+' bottle'+('' if n==1 else 's')+' of beer'
 return ''.join(count(i)+' on the wall,\n'+count(i)+'.\nTake one down, pass it around,\n'+count(i-1)+' on the wall.\n\n' for i in range(99,0,-1))
def state(s,n):return 'PRINT "'+s+'" ASK SWITCH INPUT ELSE GOTO '+str(n)
info={
'bgt45':('Bgt',113823,'Character instructions and two built-in counting loops','P',[
 ('J',fizz()),('L',bottles()),('P!JP!','!\n'+fizz()+'!'),('PZPK','ZK')]),
'printask45':('PRINTASKSWITCHINPUTCASEXGOTOACASEYGOTOBELSEGOTOC',80736,'One-based finite state machine with blank answers','PRINT "X"',[
 (state('A',3)+'\n'+state('B',0)+'\n'+state('C',2),'A\nC\nB\n'),
 ('PRINT "GO" ASK SWITCH INPUT CASE "YES" GOTO 0 CASE "" GOTO 2 ELSE GOTO 3\n'+state('B',0)+'\n'+state('C',0),'GO\nB\n'),
 ('PRINT "START" ASK SWITCH INPUT CASE "Y" GOTO 0 CASE "N" GOTO 1 ELSE GOTO 2\n'+state('NEXT',100),'START\nNEXT\n')]),
'allcaps45':('ALLCAPS',191119,'Uppercase stack, coordinates and jumps','PUSH INT 3\nprint CHAR ALL',[
 ('PUSH INT 21\nDUPLICATE\nADD\nPRINT INT 1','42'),
 ('PUSH INT 65\nALLOC 3 7\nRETRIEVE 3 7\nPRINT CHAR ALL','A'),
 ('PUSH INT 0\nINVERT\nGOTO LABEL OK\nPUSH INT 2\nLABEL OK\nPRINTLN INT 1','1\n')]),
'twentythree45':('23',202577,'23.dezsy shared memory, subtraction, jumps and indexed output','17,1,bad',[
 ('8,5,21,2,0,79,75','OK'),('10,1,4,16,66','A'),('23,8,10,1,8,27,0,8,3','321'),('22,999','255')]),
'merriment45':('Merriment',182691,'Two-dimensional codebox calls, velocity and data stacks, arithmetic and stdlib','{stdlib}\n'+play('+'),[
 ('{stdlib}\n'+play('89*o'),'H'),('{stdlib}\n'+play('8:*','foo')+play('f1+o'),'A'),('{stdlib}\n'+play('0"CBA"p'),'ABC'),('{stdlib}\n'+play('65*4+o'),'"')]),
'bqa45':('B)?A',159376,'Two variable arithmetic, swap and output','{=7}Q',[
 ('{=17}{-3}F','14'),('{=19}${=23}{+$}$F','42'),('{="RED"}${="BLUE"}F$F','BLUERED')])}
labels={k:[t[0],t[2]+' subset / '+('WASI SDK 35' if k in ('bgt45','twentythree45') else 'CPython WASI')] for k,t in info.items()}
bad={k:t[3] for k,t in info.items()}
refs={k:'esolangs.org/w/index.php?oldid='+str(t[1]) for k,t in info.items()}
def register(reg):
 for k,t in info.items():
    v='ivy50645a' if k in ('bgt45','twentythree45') else 'python'
    reg(k,v,[k] if v!='python' else ['-B','/tools/ivy50645a/main.py',k],t[4],refs[k])
