import json
def eth(s):return 'print('+json.dumps(s)+')'
def mir(s):
 assert '\n' not in s
 return 'var q = 34\nprint "' + s.replace('"','"\nprint q.char()\nprint "')+'"\n'
def star(code):return 'Funktion main()\n'+code+'\n    gebe_zurueck 0\nEnde\n\nmain()\n'
def starc(s):return star('    write_str('+json.dumps(s)+')')
def peri(s):return '."'+json.dumps(s)[1:]+'\n'
def chill(s):
 assert s.endswith('\n')
 return 'Emit: MODULE;\nWRITETEXT(STDOUT,"'+s.replace('%','%%').replace('"','""').replace('\n','%/')+'");\nEND Emit;\n'
def apdl(s):
 assert s.endswith('\n')
 return '*VWRITE\n'+s[:-1].replace('%','%%').replace('\n','%/')+'\n'
wrap={'eth10':eth,'mirelle10':mir,'starc10':starc,'peri10':peri,'chill10':chill,'apdl10':apdl}
labels={};tests={};refs={}
def put(k,n,ref,desc,*samples):
 labels[k]=[n,desc+' subset / CPython WASI']
 refs[k]=ref
 tests[k]=list(samples)
put('eth10','Ð','esolangs.org/w/index.php?title=%C3%90&oldid=182270','fractional and integral repeat, scalar assignments',
 ('x := 3\nrepeat(2.5) {\nx := x * 4\n}\nprint(x)','96.0'),
 ('x := 0\nrepeat(0.5) {\nx := x + 5\n}\nprint(x)','2.5'),
 ('x := 1\nrepeat(4) {\nx := x * 2\n}\nprint(x)','16'),
 ('repeat(3) {\nprint("ab")\n}','ababab'),
 ('x := 5\nprint(x+6)','11'))
put('mirelle10','Mirelle','github.com/impworks/mirelle','integer variables, char and print',
 ('var x = 7\nprintln x*6','42\n'),('var c = 65\nprint c.char()','A'),('print "yes"\nprintln 4+3','yes7\n'))
put('starc10','StarC','github.com/8010456-wq/starc-inous','main, Solange, integer and string output',
 (star('s = 0\ni = 1\nSolange i <= 10\ns = s + 2 * i\ni = i + 1\nEnde\nwrite_int(s)'),'110'),
 (star('write_str("OK")\nwrite_newline()'),'OK\n'),(star('a = 9\nwrite_int(a*8)'),'72'))
put('peri10','Peri','rosettacode.org/wiki/Category:Peri','postfix arithmetic, stores and text',
 ('2 4 + sto n @n printnl','6\n'),('."ok" 10 4 - print','ok6'),('8 2 / print SPACE 3 ++ print','4 4'))
put('chill10','CHILL','github.com/gcc-mirror/gcc/blob/releases/gcc-2.95/gcc/ch/chill.texi','integer declarations and WRITETEXT',
 ('Test: MODULE;\nDCL X INT;\nX := 2*9;\nWRITETEXT(STDOUT,"%C%/",X);\nEND Test;','18\n'),
 (chill('hello\n'),'hello\n'),(chill('one "two"\n3%\n'),'one "two"\n3%\n'))
put('apdl10','APDL','ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/ans_cmd/Hlp_C_VWRITE.html','scalar *SET, expressions and C-style *VWRITE',
 ('*SET,A,4\n*SET,B,A*3\n*VWRITE,B\nx=%I','x=12\n'),
 ("*SET,C,'Foo'\n*VWRITE,C,5+2\n%C %I",'Foo 7\n'),
 ('*VWRITE\nabc%/def','abc\ndef\n'))
negative='!bad'
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50610a/run.py',k],tests[k],refs[k])
