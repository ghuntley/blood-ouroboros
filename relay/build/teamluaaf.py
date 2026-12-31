import json
from teamluauu import nano as ordinary
D='__INSERT_TABLE__'
class Encoded(str):pass
tokens=['#%02x!'%n for n in range(256)]
def encode(s):return ''.join(tokens[n] for n in s.encode())
def ni(s):
 x=Encoded(D.join(map(encode,s.split(D)))+'\n')
 x.source=s
 return x
def nano(s):
 if not isinstance(s,Encoded):return ordinary(s)
 return 'module "core:main"; import "core:io"; import "core:str"; public function main(): int{var src='+json.dumps(s.source,ensure_ascii=False)+';var table="'+''.join(tokens)+'";var i=0;while(i < str.len(src)){var k=str.byte(src,i)*4;io.printString(str.sub(table,k,k+3));i=i+1;}io.printNewLine();return 0;}\n'
wrap={'ni':ni}
labels={'ni':['Ni','DeybisMelendez/ni']}
def register(reg):
 reg('ni','lua',['/tools/teamluaaf/ni.lua'],[('#29+.','42'),('#41?>=!','A'),('#3[.-]','321'),(ni('abc\n'),'abc\n')],'github.com/DeybisMelendez/ni')
