import json
def nemerle(s):
 assert s.endswith('\n')
 return 'class Hello { static Main () : void { System.Console.WriteLine ('+json.dumps(s[:-1],ensure_ascii=False)+'); } }\n'
wrap={'nemerle':nemerle}
labels={'nemerle':['Nemerle','Independent console expression subset / CPython WASI']}
def register(reg):
 reg('nemerle','python',['-B','/tools/atlas54b/nem.py'],[
 ('class A { static Main(): void { def i = 6 * 7; System.Console.WriteLine($"Result: $i"); } }','Result: 42\n'),
 ('using System.Console; class Numbers { public static Main(): void { def n = 2; WriteLine(n+3*4); } }','14\n'),
 ('using System.Console; class Foo { static Main(): void { def who = "World"; Write("Hello, "); WriteLine(who + "!"); } }','Hello, World!\n'),
 (nemerle('a"b\\c\nline2\n'),'a"b\\c\nline2\n')],'en.wikipedia.org/wiki/Nemerle?oldid=1388596186')
