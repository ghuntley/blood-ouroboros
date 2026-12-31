from json import dumps
import re
def body(s):
 assert s.endswith('\n')
 return s[:-1]
def fission(s):
 assert s.isascii()
 def escape(m):
  c=m.group()
  if c=='\n':return '"N"'
  if c=='"':return '"\'!+!"'
  return '"\''+chr(ord(c)-1)+'+!"'
 return 'R"'+"__INSERT_TABLE__".join(re.sub('[ULDR"\\n]',escape,x) for x in s.split("__INSERT_TABLE__"))+'";\n'
def roop(s):
 assert s.endswith(' ')
 return dumps(s[:-1],ensure_ascii=False)+'\nh\n'
def dstack(s):
 assert '\n@\n' not in s
 return '@0\n'+s+'\n@\nad '
def syms(s):return '{'+re.sub(r'([{}&\\\\])',lambda m:chr(92)+m.group(),body(s))+'}>\n'
def klein(s):
 assert s.isascii() and '\n' not in body(s)
 return '"'+body(s).replace('"','""B"-"d"+"')+'"@\n'
def pylons(s):
 assert '\n' not in body(s)
 return '"'+body(s).replace('"','"83*B+"')+'"c\n'
wrap={k:globals()[k] for k in 'fission roop dstack syms klein pylons'.split()}
rows=[
 ('dstack','DStack','alejandrocoria/DStack',('a6a5ck','A'),('a4a2cK','42')),
 ('roop','ROOP','alejandrocoria/ROOP',('"Hi"\nh','Hi '),('42\nh','4 2 ')),
 ('fission','Fission','C0deH4cker/Fission',("R'A+!;",'B'),('R"Hi"N;','Hi\n')),
 ('syms','Syms','CatsAreFluffy/syms',('6 7*>','42\n'),('{Hi}>','Hi\n')),
 ('klein','Klein','Wheatwizard/Klein',('"A""!"+@','b\n'),('"Hi"@','Hi\n')),
 ('pylons','Pylons','morganthrapp/Pylons-lang',('67*','[42]\n'),('"Hi"c','Hi\n'))]
labels={k:[label,repo] for k,label,repo,*_ in rows}
def register(reg):
 for i,(k,label,repo,a,b) in enumerate(rows):
  reg(k,k if i<3 else 'python',[] if i<3 else ['-B','/tools/five/go.py',k],[a,b],'github.com/'+repo)
