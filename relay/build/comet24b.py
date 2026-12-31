import json
def program(src,decl=''):
 return 'program P; '+decl+' procedure P(); begin '+src+' end;\n'
def zpl(s):
 assert s.endswith('\n')
 return program('writeln('+json.dumps(s[:-1],ensure_ascii=False)+');')
wrap={'zpl':zpl}
labels={'zpl':['ZPL','ZPL integer regions and sequential I/O / CPython WASI']}
def register(reg):
 reg('zpl','python',['-B','/tools/comet24b.py'],[(program('[R] A := Index1 * 2; [R] total := +<< A; writeln(total);','region R = [1..6]; var A: [R] integer; var total: integer;'),'42\n'),(program('n := (5 + 3) * 2; write("N="); writeln(n);','var n: integer;'),'N=16\n'),(program('[V] X := Index1; [V] n := +<< (X * X); writeln(n);','region V = [1..3]; var X: [V] integer; var n: integer;'),'14\n')],'research.cs.washington.edu/zpl/zpl_guide.pdf')
