import re
from json import dumps as q
from goteaml import line,sht
def calabash(s):
 return ' + '.join('"'+t+'"' if i%2==0 else "'"+t+"'" for i,t in enumerate(re.split('(")',s)))+'\n'
def mzs(s):
 assert s.endswith('\n') and '~x' not in s and '\nMSG' not in s
 return "<<~'MSG'.replace('~x','%c' % 34)\n"+s.replace('"','~x')+"MSG\n"
def flow(s):
 assert '"' not in s
 return 'println!("'+line(s)+'")\n'
def dado(s):
 return 'app demo.main "Message"\n in ()\n out str!\n{\n sys.print('+q(line(s))+')\n ok("")\n}\n'
def veld(s):
 return 'use std.io\nfn main() -> Unit uses io\n io.print('+q(line(s))+')\nend fn\n'
wrap={
 'calabash':calabash, 'mzs':mzs, 'flowv':flow, 'dado':dado, 'veld':veld, 'sht':lambda s:sht(s)+'\n'
}
rows=[
 ('dado','Dado','nylxiperia/Dado',(dado('hi\n').replace('"hi"','"a"+"b"'),'ab\n'),(dado('hi\n'),'hi\n')),
 ('veld','Veld','ashraf82de/veld',(veld(r'42'+'\n'),'42\n'),(veld('hi\n'),'hi\n')),
 ('mzs','mzs','morzecrew/mzs',('6*7','42'),(mzs('a"b\n'),'a"b\n')),
 ('flowv','Flow 2.0','DomioKing653/FlowV2.0',('println!(6*7)','42\n'),(flow('Hi\n'),'Hi\n')),
 ('calabash','Calabash','ryandabler/calabash',('6*7','42'),(calabash('a"b'),'a"b')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamm'+n,[],[a,b],'github.com/'+url)
