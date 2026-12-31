import re
def acidic(s):
 assert '\n' not in s and '\r' not in s
 return s+'\nwP\n'
def egshel(s):
 assert "'" not in s and '\n' not in s
 return "vsb'"+s+"'"
def loader(s):
 args=[]
 def quote(m):
  args.append(str(ord(m[0])));return '%c'
 return 'printf "'+re.sub('[%"\n;!\x27]',quote,s)+'" '+' '.join(args)
def contain(s):
 assert '\0' not in s
 return '[]'+''.join('['+str(ord(t))+']' if len(t)==1 else '"'+t+'"' for t in re.findall(r'[^"\n\r\x80-\U0010ffff]+|.',s,re.S))+'>(?/&>x)/&'
def hole(s):
 assert '"' not in s
 return '❓*"'+s+'"*\n'
def trans(s):
 assert '"' not in s
 return 'dimension X;put [X:1] -> "'+s+'";output get [X:1];\n'
wrap={'acidic30':acidic,'eg30':egshel,'loader30':loader,'contain30':contain,'hole30':hole,'trans30':trans}
meta={
'acidic30':('ACIDIC',79664,'Cyclic command stack, storage stack, registers, jumps and rotations',[('abc\nwP"','cab'),('abc\nwP/##','bca'),('a\nwPx!','xa'),('hi\nwPP','hihi')],'one row'),
'eg30':('EGSHEL',191824,'Concise assignment, listeners, histories and verbose output',[('A3;B4;C@AB;vC;A8;vC','3484'),('A1;A2;A3;A4;B2~A;vB','1'),('A"Hi";B7;vAB','Hi7'),("vsb'hello'",'hello')],'v?'),
'loader30':('Loader',69684,'Single-module variable and tape interpreter with conditions and formatted output',[('set A,B =42\nincr A\nprint A B','43\n42\n'),('A:print 1\n~A:printf "%c%n%b" 65 -3 0','A-3FALSE'),('write "HI" 0\nincr *1\nprintst 0','HJ\n')],'set 2 =3'),
'contain30':('CONTAIN',170052,'Integer boxes, delayed arithmetic, saved pointers and deletion',[('[][6][7]>*><!/&>/&/&','42'),('[][4][3]>+><!/&>/&/&','7'),('[]"Hi">(?/&>x)/&','Hi'),('[][65]>?/&/&','A')],'[1'),
'hole30':('🕳️',198049,'Recursive reversal expressions and output',[('❓*⚠️*"abc"**','cba'),('❓*⚠️*⚠️*"Hi"***','Hi'),('❓*"A"*❓*⚠️*"CB"**','ABC')],'❓*"oops"'),
'trans30':('Trans-dimensional',139795,'Sparse dimensions, indexed cell assignment, lookup and output',[('dimension X;dimension Y;put [X:1] -> -0.5;put [Y:2] -> get [X:1];output get [Y:2];','-0.5'),('output get [Z:5];output "ok";','ok'),('dimension A;put [A:2] -> 9;put [A:2] -> 7;output get [A:2];','7')],'put [X] -> 3;')
}
labels={k:[v[0],v[2]+' subset / CPython WASI'] for k,v in meta.items()}
def register(reg):
 from urllib.parse import quote
 for k,(lang,rev,desc,cases,bad) in meta.items():
  reg(k,'python',['-B','/tools/arc49730a.py',k],cases,'esolangs.org/w/index.php?title='+quote(lang)+'&oldid='+str(rev))
def gri(s):
 import json
 assert s.endswith('\n')
 return 'show '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
def meyer(s):
 params=[]
 def param(m):
  params.append(str(ord(m[0])));return '%c'
 text=re.sub('[%"\x60\r]',param,s)
 return 'package main;import \x60fmt\x60;func main(){fmt.Printf(\x60'+text+'\x60'+''.join(','+x for x in params)+')}\n'
wrap['meyer30']=meyer
def program(body):return 'package main;import \x60fmt\x60;func main(){'+body+'}'
meta['meyer30']=('Meyerand',198551,'Integer width inference, assignment and formatted output',[(program(a),b) for a,b in [('var x=3-4+2;x=x+127;fmt.Print(x)','-128'),('var x=3+2-4;x=x+127;fmt.Print(x)','128'),('var x=-30000+30002;x=x+255;fmt.Printf(\x60%d%c\x60,x,65)','257A')]],program('return 42'))
labels['meyer30']=['Meyerand',meta['meyer30'][2]+' subset / CPython WASI']
