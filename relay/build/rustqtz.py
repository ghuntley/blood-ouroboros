def reef(s):
 assert '"' not in s and '\0' not in s
 assert s.endswith("\n")
 return ' ("'+s[:-1]+'")\n'
wrap={'reef':reef}
labels={'reef':['Reef','InchanHan/reef']}
def register(reg):
 reg('reef','rustqtz',[],[('"ab" + "cd"','abcd\n'),('1 != 3','true\n'),('6 * 7','42\n'),('2 + 3 * 4','14\n'),('"hello"','hello\n')],'github.com/InchanHan/reef')
def kern_single(s):
 assert s.endswith('\n')
 import json
 body=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(39),chr(92)+chr(39)).replace(r'\"',"'+chr(34)+'").replace(' ',"'+chr(32)+'")
 return "output('"+body+"')\n"
