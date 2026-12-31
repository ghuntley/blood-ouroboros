D='__INSERT_TABLE__'
class Source(str):pass
def encode(s):
 table={ord(c):'f'*(ord(c)//15)+format(ord(c)%15,'x')+',o' for c in set(s)}
 return s.translate(table)
def minefriff(s):
 assert all(ord(c)<65536 for c in s)
 src=Source('C'+D.join(map(encode,s.split(D)))+';\n')
 src.target=s
 return src
def somonscript(s):
 import json
 t=json.dumps(s.target,ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\u0022').replace("'",r'\u0027')
 return "чоп('C'+'"+t+"'.replace(/[^]/g,c=>(n=>'f'.repeat(Math.floor(n/15))+(n%15).toString(16)+',o')(c.charCodeAt(0)))+';');\n"
wrap={'minefriff':minefriff}
labels={'minefriff':['MineFriff','Original Go subset of textual MineFriff']}
def register(reg):
 reg('minefriff','worldgodminefriff',[],[('6,7,*o;','42'),('C8*8a,o;','J'),('1,2,`\n>l?#;o~','21'),('6,v\n  >7,*o;','42')],'github.com/lyxal/Minefriff/tree/f94364f458893e342df5e2166efc19bdc499315b')
