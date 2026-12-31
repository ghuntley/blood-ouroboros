def tiger(s):
 return 'print("'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\013')+'")\n'
wrap={'tiger':tiger}
labels={'tiger':['Tiger','Appel Tiger let and standard functions subset / CPython WASI']}
def register(reg):
 reg('tiger','python',['-B','/tools/atlas31b.py'],[('let var x := 6 in print(chr(x*7+23)) end','A'),('let var s := "Seed" in print(concat(substring(s,0,2),chr(ord("a")+size(s)))) end','See'),('(print("X");print(chr(10)))','X\n')],'esolangs.org/wiki/Tiger')
