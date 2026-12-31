import json
def say(s):
 assert s.endswith('\n') and '"' not in s and '\r' not in s
 return ''.join('print "'+line+'";\n' for line in s[:-1].split('\n'))
def dictu(s):
 assert s.endswith('\n')
 body=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"',r'\x22').replace("'",r'\x27')
 return "var text = '"+body+"';\nprint(text);\n"
wrap={'embered':say}
labels={'embered':['Ember (Eddiegah)','Eddiegah/ember bytecode VM / QuickJS']}
tests=[('fn sq(n: num) -> num {return n*n;} print sq(6);','36\n'),('fn make() -> fn() -> num {let n = 0; return fn() -> num {n = n + 1; return n;};} let a = make(); print a(); print a();','1\n2\n')]
def register(reg):
 reg('embered','qjs',['--std','--script','/tools/teamjsmineehf-embered.js'],tests,'github.com/Eddiegah/ember/tree/43c7ea55d3066b38f03082bc31254eefd49e90f6')
