import json,re
def s7(s):
 def literal(t):
  if t=='__INSERT_TABLE__':return "Q={__INSERT_TABLE__} cL'}cW1 "
  if t.startswith(chr(92)):return 'N='+str(len(t))+'aW1 '
  return 'Q='+str(len(t))+'"'+t+'cL0cW1 '
 assert s.isascii()
 chunks=re.split(r'(\\+|__INSERT_TABLE__)',s)
 n=max([len(c) for c in chunks if c.startswith(chr(92))]+[1])
 assert n<=900
 return "a>16 N="+str(n)+"aS'\\ "+''.join(literal(c) for c in chunks if c)+'\n'
def dtr(s):
 assert s.endswith('\n')
 return ''.join("PRINT '"+x.replace("'","''")+"'\n" for x in s[:-1].split('\n'))
def eel(s):return 'export function main()<args> { print('+json.dumps(s)+'); return 0; }\n'
def pic(s):return ''.join('println('+json.dumps(x)+')\n' for x in s[:-1].split('\n'))
def jaws(s):return 'Script Relay ()\n'+''.join('SayString ('+json.dumps(x)+')\n' for x in s[:-1].split('\n'))+'EndScript\n'
def temp(s):return ''.join('run {empty and output('+json.dumps(x)+')}.\n' for x in s[:-1].split('\n'))
wrap={'scrip743':s7,'dtr43':dtr,'eelol43':eel,'piccola43':pic,'jaws43':jaws,'tempura43':temp}
labels={
 'dtr43':['DATATRIEVE','VAX DATATRIEVE print expressions / CPython WASI'],
 'scrip743':['Scrip7','Scrip7 registers and delimited byte strings / CPython WASI'],
 'eelol43':['Extensible Embeddable Language','Olofson EEL local scalar statements / CPython WASI'],
 'piccola43':['piccola','Piccola bindings and nullary services / CPython WASI'],
 'jaws43':['JAWS Scripting Language','JAWS script speech transcript / CPython WASI'],
 'tempura43':['Tempura','Finite interval output constraints / CPython WASI']}
refs={'scrip743':'esolangs.org/w/index.php?title=Scrip7&oldid=42839','dtr43':'vtda.org/docs/computing/DEC/VAX/AA-K079E-TE_VAX_Datatrieve_Reference_Nov87.pdf#page=80','eelol43':'github.com/chille/eel/blob/4c697b66904ba3576b4c969c9aeebd2a30e414c1/docs/docs/examples/test1.eel','piccola43':'scg.unibe.ch/archive/papers/Nier03aJPiccolaGuide.pdf','jaws43':'support.freedomscientific.com/Content/Documents/Other/ScriptManual/08-5_ChapterExercises.htm','tempura43':'www.cl.cam.ac.uk/techreports/UCAM-CL-TR-173.pdf#page=30'}
def main(body):return 'export function main()<args> { '+body+' return 0; }'
def script(body):return 'Script Test ()\n'+body+'\nEndScript'
tests={
 'scrip743':[('i=6i*7_pi','42\n'),('j>1i=3j=4i+j_pi','7\n'),("Q={abcd} cL'}cW1",'abcd'),('Q=3"xyzN=2cW1','xy')],
 'eelol43':[(main('local x = 6; print(x*7);'),'42'),(main('print(2+3*4);'),'14'),(eel('a\n'),'a\n')],
 'jaws43':[(script('var string s\nlet s = "x"\nSayString (s+s)'),'xx\n'),(script('SayString ("a"+"b")'),'ab\n'),(jaws('1\n2\n'),'1\n2\n')],
 'dtr43':[("PRINT 'a '|'b'",'a b\n'),("PRINT 'a '||'b'",'ab\n'),("PRINT 6*7",'42\n')],
 'tempura43':[('run {len 2 and always output(3*4)}.','12\n'*3),('run {empty and output(1+3)}.','4\n'),(temp('abc\n'),'abc\n')],
 'piccola43':[('x = 7\nprintln(x * 6)','42\n'),('hello: println("hi")\nhello()\nhello()','hi\nhi\n'),(pic('a\nb\n'),'a\nb\n')]}
bad={'scrip743':'Q=5"xy','eelol43':main('print(unknown);'),'jaws43':script('SayString (4)'),'tempura43':'run {len -1 and output(1)}.','dtr43':"PRINT 'a",'piccola43':'undefined()'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc49743a/go.py',k],tests[k],refs[k])
