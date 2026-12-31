def yes(s):
 assert s.endswith('\n') and not s.endswith('\n\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
wrap={'yes':yes}
labels={'yes':['Yes (nilq)','nilq/yes']}
def register(reg):
 reg('yes','ruby',['--disable-gems','/tools/rubyrm/main.rb'],[('print(6 * 7)\n','42\n'),('a = 3\nprint(a + 4)\n','7\n'),(yes('a\\b🐍\n'),'a\\b🐍\n')],'github.com/nilq/yes')
def dart(s):
 import re
 assert s.endswith('\n')
 parts = re.split("(['\"\n\r])",s[:-1])
 return "void main(){print(["+",".join("String.fromCharCode("+str(ord(p))+")" if i%2 else "r'"+p+"'" for i,p in enumerate(parts))+"].join());}\n"
wrap['dart']=dart
