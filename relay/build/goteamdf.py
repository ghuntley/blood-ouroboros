from json import dumps
def extract(s):
 return '(String.format "%v" '+dumps(s,ensure_ascii=False)+')\n'
def helium(s):
 assert s.endswith('\t\n') and '"' not in s and '\n' not in s[:-2]
 return 'mod main\nfn main(){println("'+s[:-2]+'")}\n'
wrap={'helium':helium,'extract':extract}
labels={'helium':['Helium','heliumlang/helium'],'extract':['Extract','DeedleFake/extract']}
def register(reg):
 reg('extract','goteamdfextract',[],[('(String.to_upper "test")','TEST'),(extract('abc\n'),'abc\n')],'github.com/DeedleFake/extract')
 reg('helium','goteamdfhelium',[],[('mod main\nfn main(){println(6*7)}','42\t\n'),(helium('abc\t\n'),'abc\t\n')],'github.com/heliumlang/helium')
def golem(s):
 from goteamde import compact_golem
 return compact_golem(s)[:-1]+'\t\n'
def boi(s):
 from goteaml import line
 import re
 parts=re.split(r'([\s"\[\]\\;])',line(s))
 args=['[int '+str(ord(p))+']' if i%2 else p for i,p in enumerate(parts) if p]
 return 'boi, '+' '.join(args)+' boi\n'
