import json,re
def quickmacros(s):
 assert s.isascii() and s.endswith('\n')
 text=re.sub(r"""["'\x00-\x1f\\]|\[(?=\d|\])""",lambda m:'['+str(ord(m[0]))+']',s[:-1])
 return 'out "'+text+'"\n'
def sequencel(s):
 # Explicit character conversion avoids relying on quoted-quote semantics.
 return 'main(args(2)) := '+' ++ [intToAscii(34)] ++ '.join(json.dumps(x) for x in s.split('"'))+';\n'
def tutoriald(s):
 return 'WRITE '+json.dumps(s)+';\n'
def program(s):
 return 'options gen2\n[export]\ndef main() {\n'+s+'\n}\n'
def daslang(s):
 t=json.dumps(s).replace('{','\\{').replace('}','\\}')
 return program('print('+t+')')
wrap={'daslang':daslang,'tutoriald':tutoriald,'sequencel':sequencel,'quickmacros':quickmacros}
labels={'daslang':['Daslang','Daslang gen2 entry-point subset / Python WASI'],'tutoriald':['TutorialD','Rel scalar statements, loops and expressions / Python WASI'],'sequencel':['SequenceL','Recursive functions, sequence and reduction subset / Python WASI'],'quickmacros':['Quick Macros','Typed variables, counted loops and output subset / Python WASI']}
cases={
'quickmacros':[('int i\nfor i 1 4\n\tout i*i','1\n4\n9\n'),('str s="hello"\nout len(s)+2','7\n'),('int x=6\nout x*7','42\n'),(quickmacros('a[65] "Q"\n\t\n'),'a[65] "Q"\n\t\n')],
'sequencel':[('f(n) := 1 when n <= 1 else n*f(n-1); main(args(2)) := f(6);','720'),('fac(n) := product(1 ... n); main(args(2)) := fac(5)+size(1 ... 7);','127'),('main(args(2)) := "A" ++ [intToAscii(66)] ++ "C";','ABC'),(sequencel('x"\nY'),'x"\nY')],
'tutoriald':[('BEGIN; VAR i INTEGER INIT(1); WHILE i <= 3; WRITELN i*i; i := i+1; END WHILE; END;','1\n4\n9\n'),('VAR x INTEGER INIT(6); IF x > 3 THEN WRITE x*7; ELSE WRITE 0; END IF;','42'),('WRITE "a" || "b"; WRITELN 5+2;','ab7\n'),(tutoriald('hi "q"\n'),'hi "q"\n')],
'daslang':[(program('let x = 6*7\nprint("value={x}\\n")'),'value=42\n'),(program('let name = "test"\nprint("{name}:{length(name)}")'),'test:4'),(program('var n = 1\nwhile (n < 4) {\nprint("{n}")\nn += 1\n}'),'123'),(daslang('X"Y{a}\\n\n'),'X"Y{a}\\n\n')]}
refs={'quickmacros':'quickmacros.com/help/Commands/IDP_OUT.html','sequencel':'rosettacode.org/wiki/Category:SequenceL','tutoriald':'reldb.org/TutorialD.html','daslang':'daslang.io/doc/reference/tutorials/01_hello_world.html'}
def register(reg):
 for n in wrap:reg(n,'python',['-B','/tools/pulse21a/run.py',n],cases[n],refs[n])
