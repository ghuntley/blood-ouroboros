def tfactor(s):
 import re
 assert s.startswith('"') and s.endswith('"\n') and s[-3]!='\\'
 assert not re.search(r'(?<!\\)"',s[re.search(r'\s',s[:-1]).start():-2])
 return s[:-1]+' .\n'
wrap={'tfactor':tfactor}
labels={'tfactor':['TFactor','logannc/tfactor-rust']}
def register(reg):
 reg('tfactor','teamrustnl',[],[('6 7 * .','42\n'),('2 dup + .','4\n'),('" hello world " .','" hello world "\n'),('8 8 + .','16\n')],'github.com/logannc/tfactor-rust')
