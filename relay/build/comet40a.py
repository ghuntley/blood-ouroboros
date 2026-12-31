def quote(s):
    assert s.isascii()
    return '"'+s.translate({34:'\\"',92:'\\\\',10:'\\n',13:'\\r',9:'\\t'})+'"'
def script(s):return 'print '+quote(s)+'\n'
def sharp(s):return 'public class Relay { public static void main(String[] args) { System.Console.Write('+quote(s)+'); } }\n'
def elastic(s):return 'package relay; import basic; basic.print('+quote(s)+');\n'
wrap={'scriptbasic':script,'jsharp':sharp,'elastic':elastic}
labels={'scriptbasic':['ScriptBasic','Local ScriptBasic scalar commands / Python WASI'],'jsharp':['J#','Local J# console application subset / Python WASI'],'elastic':['ElastiC','Local elastiC packages and functions / Python WASI']}
def js(body):
    return 'public class Demo { public static void main(String[] args) { '+body+' } }\n'
def ec(body):
    return 'package demo; import basic; '+body+'\n'
tests={
'scriptbasic':[('a=4\nprint a*3+1,",",a-1\nprint\n','13,3\n'),
 ('s="testing"\nprint left(s,4),len(s),chr(33)\n','test7!'),
 ('print "a","b","c"\n','abc')],
'jsharp':[(js('int k=7; System.Console.WriteLine(k*6);'),'42\n'),
 (js('String word="ab"; System.Console.Write(word+"cd");'),'abcd'),
 (js('int x=2147483647; x=x+1; System.Console.Write(x);'),'-2147483648')],
'elastic':[(ec('function twice(x) { return x*2; } basic.print(twice(21));'),'42'),
 (ec('function greet(name) { basic.print("Hi ",name,"!"); } greet("Ada");'),'Hi Ada!'),
 (ec('local n=7; basic.print((n+1)*2);'),'16')]}
negative={'scriptbasic':'print 2;4\n','jsharp':js('int x="not a number";'),'elastic':ec('function f(x){return x;} f(2,3);')}
refs={'scriptbasic':'scriptbasic.org/docs/ug/ug_9.2.html','jsharp':'download.microsoft.com/download/1/6/d/16d24ada-5317-4de1-b2b2-890b51813d6e/VS2005_JSharp_en-us.pdf','elastic':'rosettacode.org/wiki/Category:ElastiC'}
for name in tests:
    sample='H"i\\there\n'
    tests[name].append((wrap[name](sample),sample))
def register(reg):
    for name in labels:reg(name,'python',['-B','/tools/comet40a/scalar.py',name],tests[name],refs[name])
