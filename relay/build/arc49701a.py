import json,re
D='__INSERT_TABLE__'
labels={
 'planesa01':['Planes','Plane stack, link and arithmetic VM / QuickJS'],
 'zerobin01':['0bIN','Normalized tape, counted loops and binary operator groups / Python'],
 'inputset01':['InputSet','String replacement, variables and nested control / Python'],
 'kofthat01':['KofThatChickonBonkHeadAndEatITAfterDinnerWithTHeKids0rElseWEwIllDiE,S0PleseDoITForUSWhiLeWestillAreALIVEPLEASE!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!','State, jumps and stack subset / Python'],
 'lingind01':['Lingua Indeterminatum','Expression, variable and loop subset / Python'],
 'spade01':['SPADE','Declaration, assignment and expansion subset / Python']}
chars={i:("'"+chr(i+33)+"'!-.") if chr(i).isspace() else "'"+chr(i)+"." for i in range(128)}
def encode(s):
 assert s.isascii()
 return s.translate(chars)
class Frame(str):pass
def frame(s,p,q):
 z=Frame(p+s+q)
 if hasattr(s,'raw'):z.raw=s.raw;z.middle=s.middle
 return z
def planes(s):
 t=D.join(map(encode,s.split(D)))
 z=Frame(t+'H');z.middle=t;z.raw=s
 return z
def zero(s):return frame(s,'$:{“','”}:=:;')
def inp(s):return frame(s,'output ','')
def kofprog(s):return "AHhHhhhH!!!!!\n"+s+"\nYou: Nah, I'm good"
def kof(s):return frame(s,"AHhHhhhH!!!!!\nIllSAyiToKay? : (",")\nYou: Nah, I'm good")
def lit(s):
 return json.dumps(s,ensure_ascii=False).replace('{',r'\x007b').replace('}',r'\x007d').replace('“',r'\x201c').replace('”',r'\x201d')
def printlit(s):return 'print('+lit(s)+');'
def ling(s):
 if not hasattr(s,'raw'):return printlit(s)
 a,b=s.split(s.middle)
 out=[printlit(a)]
 for part in re.split(r'(\s+)',s.raw):
  if not part:continue
  if part.isspace():out.append(printlit(encode(part)))
  else:out.append('for cc in '+lit(part)+' {print("\'"+cc+".");};')
 out.append(printlit(b))
 return ''.join(out)
def spade(s):return 'print '+json.dumps(s)+'.\n'
wrap=dict(planesa01=planes,zerobin01=zero,inputset01=inp,kofthat01=kof,lingind01=ling,spade01=spade)
def register(reg):
 def add(k,n,tests,suffix):
  reg(k,'python' if suffix else 'qjs',['-B','/tools/arc49701a_'+suffix+'.py'] if suffix else ['--std','--script','/tools/arc49701a.js'],tests,'esolangs.org/w/index.php?oldid='+str(n))
 add('planesa01',160375,[("'A:. .H",'AA'),("'B'!-.H",'!'),(">'z.H\n'a.h",'az')],'')
 add('zerobin01',183339,[('$:{++++}:=:;','4'),('$:{3(++)}:=:;','6'),('$0b00101011=;','1'),(zero('hi'),'hi')],'b')
 add('inputset01',190675,[('set x abc\nreplace 2 x Z\noutput (x)','aZc'),('set x abc\noutput {x}','3'),('for abc {\nif $ b [\noutput $\n]\n}','b')],'c')
 add('kofthat01',191509,[(kofprog('IllSAyiToKay? : (Hi)\nWhYWoNTuLIstEnTomE?!!!!'),'HiHi'),(kofprog('REmBeRThiSfOrLaTeROakaY? : (hi)\nY0UknoWHaTFoRgetThe1ThInGIsaId'),'hi'),(kofprog('IllSAyiToKay? : (a)\nPLEASE!!!!!\nIllSAyiToKay? : (b)\nWhYWoNTuLIstEnTomE?!!!!'),'aa')],'d')
 add('lingind01',188559,[('print(6*7)','42'),('var aa<-2;aa<-aa^3;print(aa)','8'),('for cc in "abc" {print(cc+cc);}','aabbcc')],'e')
 add('spade01',63908,[('var a. a : "AB". print a a.','ABAB'),('var b. b : "a.b". print ~b.',r'a\.b'),('var x. x : "z". x : x x. print x.','zz')],'f')
