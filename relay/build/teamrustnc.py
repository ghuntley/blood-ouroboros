def jawad(s):
 assert s.endswith(chr(10))
 return 'function main = print("'+s[:-1]+'")\n'
wrap={'jawadlang':jawad}
labels={'jawadlang':['Unnamed Lang (jawadcode)','jawadcode/unnamed-lang']}
def register(reg):
 reg('jawadlang','teamrustnc',[],[('function main = print(6*7)','42\n'),('function main = print("Hi")','Hi\n'),('function main = print(14+28)','42\n')],'github.com/jawadcode/unnamed-lang')
def bangla(s):
 assert s.endswith('\n') and '`' not in s and '$' not in s and '\n' not in s[:-1]
 return "print_koro(`"+s[:-1].replace('\\','\\\\').replace('"','\\"')+"`);\n"
def bip(s):
 import json
 return 'say '+json.dumps(s).replace(chr(96),r'\u0060')+' without a new line'
