from goteaml import line
from json import dumps
def raw(s):
 assert '"' not in s
 return '"'+line(s)+'"'
def sysone(s):
 assert '{' not in s
 return 'show '+dumps(line(s),ensure_ascii=False)+'\n'
def single(s):
 return "'"+dumps(line(s),ensure_ascii=False)[1:-1].replace('\\"','\\x22').replace("'","\\x27")+"'"
def prism_single(s):return 'print('+single(s)+')\n'
def av_single(s):return 'pckg main; fun main() | void { print('+single(s)+'); }\n'
wrap={'sen':lambda s:'out('+raw(s)+')\n','glimmer':lambda s:'print('+raw(s)+')\n','sysonescript':sysone}
rows=[
 ('sen','Sen','Toranian/sen','fn triple(x) { x*3 } out(triple(14))'),
 ('glimmer','Glimmer','DanielRJohnson/Glimmer','x = 0; while x < 6 { x += 1 } print(x*7)'),
 ('sysonescript','SysOneScript','DonaldMurillo/system-one-playground','make n 6\nshow n * 7')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamcd'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
def gates_q(s):return dumps(line(s),ensure_ascii=False).replace(chr(39),chr(92)+"x27")+"\n"
