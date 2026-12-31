from goteaml import line
from goteamcd import single
from json import dumps
def dune(s):
 return 'fmt.println('+single(s).replace(chr(96),r'\x60')+')\n'
def symlang(s):
 assert '"' not in s
 return '✉ "'+line(s)+'"; \n'
def ork(s):
 assert '{{' not in s
 return 'fn main() { exit('+dumps(line(s),ensure_ascii=False)+'); }\n'
wrap={'ork':ork,'symlang':symlang}
labels={'ork':['ork','jm3s4/ork'],'symlang':['Symlang','oliversabler/symlang']}
def register(reg):
 reg('symlang','goteamcqsymlang',[],[('• n ← 6; ✉ n × 7;','42\n'),(symlang('abc\n'),'abc\n')],'github.com/oliversabler/symlang')
 reg('ork','goteamcqork',[],[('import message; fn main() { message.static { content = "test"; wait = false; } exit("ok"); }','test\nok\n'),(ork('abc\n'),'abc\n')],'github.com/jm3s4/ork')
