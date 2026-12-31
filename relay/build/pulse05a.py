def encode(s):
 assert '|' not in s
 return '|^'+s
wrap={'dogless':encode}
labels={'dogless':['Dogless','Self-modifying string interpreter / Python WASI']}
controls=[('hallo|$ae','hello'),('abc|<?def','cbadef'),('abc|>?def','abcfed'),('abc|?def','fedcba'),('abc|"xyz"q','abcq'),('a|!b',''),('abc|>>?de|fg','abcdegf'),(encode('a!$"\\\n'),'a!$"\\\n')]
def darkbasic(s):
 assert s.endswith('\n') and '\r' not in s
 def quote(line):
  return '"'+line.replace('"','"+chr$(34)+"').replace('|','"+chr$(124)+"')+'"'
 return ''.join('print '+quote(line)+'\n' for line in s[:-1].split('\n'))
def linq(s):
 assert s.endswith('\n')
 return 'from item in new[] { @"'+s[:-1].replace('"','""')+'" } select item\n'
def ucode(s):
 import json
 assert s.isascii() and s
 parts=json.dumps([s[:1],s[1:]]).replace('%}',r'%\u007d').replace('}}',r'\u007d\u007d')
 return '{% for (let part in '+parts+'): %}{{ part }}{% endfor %}\n'
wrap.update(darkbasic=darkbasic,linq=linq,ucode=ucode)
labels.update(darkbasic=['DarkBASIC','Classic numeric, string, FOR and PRINT subset / Python WASI'],linq=['LINQ','C# query comprehension subset / Python WASI'],ucode=['ucode','Template expression and iteration subset / Python WASI'])
cases={'dogless':controls,'darkbasic':[
 ('a=0\nfor i=1 to 5\na=a+i*i\nnext i\nprint a\n','55\n'),
 ('s$="dragon"\nPRINT upper$(left$(s$,3))+chr$(33)\n','DRA!\n'),
 ('for n=3 to 1 step -1\nprint str$(n)\nnext n\n','3\n2\n1\n'),
 (darkbasic('a"b|c\n\\z\n'),'a"b|c\n\\z\n')],
 'linq':[
 ('from n in new[] { 2,4,1,3 } where n % 2 == 0 orderby n descending select n*n','16\n4\n'),
 ('from x in new[] { 1,2,3 } let y = x*7 where y>7 select y+1','15\n22\n'),
 ('from s in new[] { "b", "a" } orderby s select s+"!"','a!\nb!\n'),
 (linq('many\n"words"\\x\n'),'many\n"words"\\x\n')],
 'ucode':[
 ('{% let total = 7 * 6; %}{{ total+1 }}','43'),
 ('{% for (let x in [1, 2, 3]): %}{{ x * x }} {% endfor %}','1 4 9 '),
 ('Hello {{ uc("guest") }}!','Hello GUEST!'),
 (ucode('abc{%xyz\n'),'abc{%xyz\n')]}
refs=dict(dogless='esolangs.org/wiki/Dogless',ucode='ucode-lang.org/manual/',linq='learn.microsoft.com/en-us/dotnet/csharp/linq/get-started/query-expression-basics',darkbasic='pldb.io/concepts/darkbasic.html')
def register(reg):
 for k,v in cases.items():reg(k,'python',['-B','/tools/pulse05a/'+k+'.py'],v,refs[k])
