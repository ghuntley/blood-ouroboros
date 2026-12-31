import json
def tinyhaji(s):
 assert s.endswith('\n') and all(ord(c)<=65535 for c in s)
 body=json.dumps(s[:-1])[1:-1].replace(chr(92)+'"',r'\u0022').replace("'",r'\u0027')
 return "print('"+body+"')\n"
def tome(s):
 assert s.isascii()
 return 'def main is '+json.dumps(s)+' swap 2nd + swap while 2nd 2nd > do 2nd 2nd - 2nd 1 1 syscall3 + ; drop drop ;\n'
wrap={'tinyhaji':tinyhaji,'tome':tome}
labels={'tinyhaji':['TinyLang (Haji Rufai)','hajirufai/tinylang'],'tome':['Tome','DanielEJones/tome']}
def register(reg):
 for n,f,t in [('tinyhaji','tinyhaji',[('let double = (x) => x * 2\nprint(double(21))','42\n'),('fn add(a, b = 3) { return a + b }\nprint(add(7))','10\n')]),('tome','tomerun',[('def main is 6 7 * . ;','42\n'),('def twice is dup + ; def main is 13 twice . ;','26\n')])]:
  reg(n,'python',['-B','/tools/goteampyqtq/'+f+'.py'],t+[(wrap[n]('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/'+labels[n][1])
