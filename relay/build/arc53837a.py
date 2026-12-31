from json import dumps
def qq(s):return '"'+s.replace('"','""')+'"'
def mumath(s):return 'A:'+qq(s)+'$PRINT(A)$'
def methesis(s):
 assert '”' not in s and '“' not in s
 return 'main(output(string(“'+s+'”)))\n'
def colun(s):
 assert s.endswith('\n')
 return 'Program Start;\nProgram call function: Print;\nProgram Print '+dumps(s[:-1],ensure_ascii=False)+';\nProgram End;\n'
def isis(s):return '(set x '+dumps(s,ensure_ascii=False)+') (print x)'
def tale(s):return 'if int_lt(0,1) then '+qq(s)+' else "" fi'
marker='__INSERT_TABLE__'
def num(n):
 return 'U'*(n//100)+'B'*(n//10%10)+'N'*(n%10)+'OSE!'
codes={i:num(i) for i in range(256)}
def encode(s):return s.encode().decode('latin1').translate(codes)
class Commands(str):pass
def newt(s):
 result=Commands(marker.join(map(encode,s.split(marker))))
 result.raw=s
 return result
def psl(s):
 if not isinstance(s,Commands):return '(Prin2 (Car (Cons '+qq(s)+' NIL)))'
 alphabet=sorted(set(s.raw+'0123456789abcdefX'))
 code=['(setq V (mkvect '+str(max(map(ord,alphabet)))+'))']
 for c in alphabet:code.append('(putv V '+str(ord(c))+' "'+encode(c)+'")')
 return ''.join(code)+'(mapc (string2list '+qq(s.raw)+') (function (lambda (x) (prin2 (getv V x)))))'
wrap=dict(tale53837=tale,isis53837=isis,colun53837=colun,methesis53837=methesis,psl53837=psl,newt53837=newt,mumath53837=mumath)
def cp(s):return 'Program Start;\nProgram call function: Print;\nProgram Print '+s+';\nProgram End;'
data={
'newt53837':('Newtons! Buts','Scalar loops, accumulator arithmetic and ASCII output','esolangs.org/w/index.php?title=Newtons!_Buts&oldid=207611',[
('NNNSTE!','321'),('BBBBBBNNNNNO','A'),('UBET','109'),('BNOSE!NNNT','\x0b3')],'NE!'),
'tale53837':('TALE','Character rows, lazy conditionals and primitive predicates','lutzhamel.github.io/CSC493/docs/intro-fp-barendregt.pdf#page=179',[
('if int_lt(6,7) then "yes" else "no" fi','yes'),('"abcd"[3]','c'),('if int_eq(4,5) then "x"[9] else "he said ""ok""" fi','he said "ok"'),('if bool_eq(true,false) then 0 else 42 fi','42')],'"bad"[0]'),
'isis53837':('ISIS','MIT Isis lexical procedures, bindings and prefix operators','mf.media.mit.edu/pubs/thesis/agamanolisPHD.pdf#page=41',[
('(set f (proc (x) (if (< x 2) 1 (* x (f (- x 1)))))) (print (f 5))','120'),
('(set double (proc (n) (+ n n))) (print (double 21) newline)','42\n'),
('(set a 9) (set b 12) (print (+ (* a a) (* b b)))','225'),
('(print "hello" newline)','hello\n')],'(print (foo 5))'),
'colun53837':('Colun','Program scope, Print selection and scalar expressions','rosettacode.org/wiki/Category:Colun?oldid=396195',[
(cp('"Hello, World!"'),'Hello, World!\n'),(cp('6 * 7'),'42\n'),
(cp('2 + (8 - 1) * 3'),'23\n'),(cp('"sun" + "rise"; Program Print "ok"'),'sunrise\nok\n')],'Program Start; Program Print "x"; Program End;'),
'methesis53837':('Methesis','Nested native string calls, output sequencing and main','esolangs.org/w/index.php?title=Methesis&oldid=79621',[
('main(output(string(“Hello, World!”)))','Hello, World!'),
('main( output(string(string(0042))) )','42'),
('main(output(string(“cat”)),output(string(003)))','cat3'),
('main(\noutput(\nstring(“x y”)\n)\n)','x y')],'main(string(output(string(“oops”))))'),
'psl53837':('PSL','Utah Portable Standard Lisp pairs, arithmetic and output','softwarepreservation.computerhistory.org/LISP/utah/USCP-Portable_Standard_LISP_Users_Manual-TR_10-1984.pdf#page=130',[
('(SETQ X 6) (PRIN2 (TIMES2 X 7))','42'),
('(Prin2 (Car (Cdr (Cons 1 (Cons 8 Nil)))))','8'),
('(Prin2 (Plus2 9 (Difference 12 3))) (TerPri)','18\n'),
('(Prin2 "say ""yes""")','say "yes"')],'(PRIN2 (CAR NIL))'),
'mumath53837':('muMath','muMATH-70 command expressions using its muSIMP printer and list operations','vtda.org/docs/computing/TheSoftWarehouse/8702-100-01_muSIMP-muMATH-70_Reference_1979.pdf#page=88',[
('X:6$PRINT(X*7)$','42'),('PRINT(FIRST(REST(LIST(1,2,3))))$','2'),
('PRINT(2+3*4)$SPACES(2)$PRINTLINE(1)$','14  1\r\n'),
('PRINT("It says ""yes""")$','It says "yes"')],'PRINT(FIRST(LIST()))$')
}
labels={k:[n,d+' / CPython WASI'] for k,(n,d,*_) in data.items()}
def register(reg):
 for k,(n,d,ref,t,bad) in data.items():reg(k,'python',['-B','/tools/arc53837a/guest.py',k],t,ref)
