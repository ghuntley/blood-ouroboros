def q(s):
 return s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
def quick(s):
 assert s.endswith('\n')
 return 'dim msg = "'+q(s[:-1])+'"\nprint(msg)\n'
def badgerscript(s):
 return 'function main(){ print("'+q(s)+'"); }\n'
wrap={'quick':quick,'badgerscript':badgerscript}
labels={'quick':['QUICK (CFFinch62)','CFFinch62/QUICK'],'badgerscript':['BadgerScript','moefh/badgerscript']}
def register(reg):
 reg('quick','cmoruquick',[],[('dim x = 5\nprint(x + 3)\n','8\n'),('print(6 * 7)\n','42\n'),(quick('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/CFFinch62/QUICK')
 reg('badgerscript','cmorubadgerscript',[],[('function main(){ var x = 5; print(x+3); }\n','8'),('function main(){ print(6*7); }\n','42'),(badgerscript('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/moefh/badgerscript')
