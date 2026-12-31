import json,string
D='__INSERT_TABLE__'
abc='0123456789Xabcdef'
def octet(n):
 bit='0';o=''
 for b in f'{n:08b}':
  o+=('f' if bit!=b else '')+'v';bit=b
 return o+('f' if bit=='1' else '')+'!'
def field(s,k):
 return s.translate({i:fmt(i) for i in range(128)}) if (fmt:=formats.get(k)) else s
formats={'eight26':octet,'dukk26':octet,'threeh26':lambda i:f'2{i}2002','deskin26':lambda i:f'{i} '}
class Generated(str):pass
def gen(s,t):
 p=Generated(t);p.payload=s;return p
def expand(s,k):
 return D.join(field(t,k) for t in s.split(D))
def three(s):
 assert s.isascii()
 return gen(s,expand(s,'threeh26'))
def desk(s):
 assert s.isascii() and chr(0) not in s
 return gen(s,'1 '+expand(s,'deskin26')+'0')
def eight(s):
 assert s.isascii()
 return gen(s,expand(s,'eight26'))
head='Unroll\nCut\nStick to wall\nScribble "'
end='"\nUnstick\nThrow Away\n'
def dukk(s):
 assert '"' not in s and '\n' not in s
 return gen(s.payload,head+s+end)
def qwerty(s):
 # Map table digits to one-byte macros, fixed scaffolding uses a separate alphabet
 keys='ghijklmnopqrstuvwxyzABCDEFGHIJKLMOPQRSTUVWYZ_@#$%&*+=?<>^~'
 source=s.payload
 from collections import Counter
 fixed=[c for c,n in Counter(source.replace(D,'')).most_common() if c not in abc]
 enc={c:c for c in abc}
 # protect f and v until all numeric rules are expanded
 safe=[a for a in keys if a not in 'vf~@#=']
 enc.update(zip(fixed,safe))
 for j,c in enumerate(fixed[len(safe):]):enc[c]='.'+safe[j]
 assert '~' not in safe or len(fixed)<=len(safe)
 code=D.join(t.translate(str.maketrans(enc)) for t in source.split(D))
 # f must expand first and later rules must not touch output command words
 trans='/f/'+octet(102)+'/'
 trans+=''.join('/'+enc[c]+'/'+octet(ord(c))+'/' for c in list(abc)+sorted(fixed,key=lambda c:-len(enc[c])) if c!='f')
 trans+='/~/'+head.replace('"',r'\"')+'//@/'+end.replace('"',r'\"')+'/'
 return trans+'"~'+code+'@";'+chr(96)+'[:;#=:!]'
nh="PROGRAM_NAME='Demo'\nDEFINE_DEVICE\ndvDebug = 0:0:0;\nDEFINE_START\n"
def net(s):
 assert "'" not in s and '\r' not in s
 return nh+'send_string dvDebug, "\''+s.replace('\n',"',10,'")+'\'";\n'
wrap={'threeh26':three,'netlinx26':net,'qwerty26':qwerty,'dukk26':dukk,'eight26':eight,'deskin26':desk}
def plain(s):
 p=s.payload
 # reserve escape triplets for unsafe or decimal characters
 safe='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ' 
 chars=sorted(set(p.replace(D,'')+abc))
 raw=[c for c in chars if not c.isspace() and c not in '0123456789,:~']
 bad=[c for c in chars if c not in raw]
 keys={c:'~'+safe[i]+'!' for i,c in enumerate(bad)}
 # protect literal digits via trans, other delimiters via encoding
 src=p.translate(str.maketrans({c:keys[c] for c in bad if not c.isdigit()}))
 rules=[(c,keys[c]) for c in bad if c.isdigit()]+[(keys[c],field(c,'threeh26')) for c in bad]+[(c,field(c,'threeh26')) for c in raw]
 return 'set item '+json.dumps(src)+'\ntrans item ['+','.join(x+':'+y for x,y in rules)+'] item\nout item\n'
def precog(s):
 p=s.payload
 assert '\x1d' not in p and '\x1e' not in p
 # first quote the digits and blanks, then lower symbolic character codes
 reserve='~'
 while reserve in p:reserve+='~'
 keys={c:chr(3)+chr(65+i)+chr(4) for i,c in enumerate('0123456789 ')}
 rules=list(keys.items())+[(keys[c],field(c,'deskin26')) for c in keys]+[(c,field(c,'deskin26')) for c in sorted(set(p.replace(D,'')+abc)-keys.keys())]
 # terminal marker and initial 1 survive the translation as reserved multi symbols
 x,y=chr(1),chr(2)
 assert x not in p and y not in p
 rules+=[(x,'1 '),(y,'0')]
 return ''.join(k+'\x1e'+v+'\x1d\x1d' for k,v in reversed(rules))+x+p+y
labels={'threeh26':['3-h','Single-root addition, tripling and ASCII output with reset'],'netlinx26':['NetLinx','Startup events, SEND_STRING to virtual debug port, composed strings, arithmetic and ITOA'],'qwerty26':['Qwerty','Replacement rules, string mode, stack and tape arithmetic, flat loops'],'dukk26':['DukkTap','Roll, cut, attach, scribble, unstick and execute tape state machine'],'eight26':['8-Bit','Eight binary cells, pointer, direction and packed bit output'],'deskin26':['Deskin','Nonnegative byte operands, decrement-and-skip and character output']}
refs={k:'esolangs.org/w/index.php?title='+labels[k][0]+'&oldid='+r for k,r in [('threeh26','168721'),('qwerty26','197891'),('dukk26','201551'),('eight26','120405'),('deskin26','155040')]}
refs['netlinx26']='github.com/github-linguist/linguist/blob/ebda35ed17a8c60935e25f0a9845507b1417e479/samples/NetLinx/volume-array.axs'
def send(expr):return nh+'send_string dvDebug, "'+expr+'";'
def tape(t):return head+t+end
controls={
 'threeh26':[('2722002','H'),('2222000102','B'),('26020:25200202','A\0')],
 'netlinx26':[(send('itoa(6*7)'),'42'),(send("'Hello',33"),'Hello!'),(send("64+1,'=',itoa(1+8*8)"),'A=65')],
 'qwerty26':[("'';'''+|",'5 '),('/t/XYZ/"t":!:!:!','ZYX'),('"Hi";'+chr(96)+'[:;#=:!]','Hi'),('"A":;#:*!',chr(4225))],
 'dukk26':[(tape('Test'),'Test'),(tape(''),''),
 ('Unroll\nCut\nStick to self\nScribble "A"\nScribble "B"\nUnstick\nThrow-Away','AB')],
 'eight26':[('vfvfvvfvfvvv','H'),('vfv>vvvvvv','@'),('>f:>v:>vvvvvvv',chr(127))],
 'deskin26':[('1 72 105 0','Hi'),('0 88 66 67 0','BC'),('1 0 88 65 0','\0A')]}
bad={'threeh26':'25','netlinx26':send('itoa(3+)'),'qwerty26':':','dukk26':'Unroll\nCut\nStick to self\nScribble "loop"\nThrow Away','eight26':'fvv','deskin26':'1 64 1'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50626a.py',k],controls[k],refs[k])
