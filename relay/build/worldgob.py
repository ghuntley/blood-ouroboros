D='__INSERT_TABLE__'
class Target(str):pass
def push(n):return ' '*(5+n)+'+'
def inst(n):
 if 48<=n<=57:return push(n-48)+'.'
 if 96<=n:return ' +'+push(n-96)+'* .'
 return push(n)+' .'
table={n:inst(n) for n in range(128)}
def encode(s):
 for c in set(s):
  assert ord(c)<65536
  if ord(c) not in table:table[ord(c)]=inst(ord(c))
 return s.translate(table)
def starry(s):
 item=Target(push(96)+D.join(map(encode,s.split(D)))+'\n')
 item.target=s
 return item
wrap={'starry':starry}
labels={'starry':['Starry','inazak/starry']}
def register(reg):
 reg('starry','worldgobstarry',[],[(push(6)+push(7)+'  *.\n','42'),(push(65)+' .\n','A'),(starry('a0X\n'),'a0X\n')],'github.com/inazak/starry')
def sylheti(s):
 import teamjsby
 orig=teamjsby.sylheti(s.target)
 assert orig.startswith("কও(") and orig.endswith(")\n")
 body=orig[3:-2]
 return "কও(' '.repeat(101)+'+'+("+body+"+String.fromCharCode(10)).replace(/[^]/g,c=>(n=>n>=48&&n<=57?' '.repeat(n-43)+'+.':n>=96?' +'+' '.repeat(n-91)+'+* .':' '.repeat(n+5)+'+ .')(c.charCodeAt(0))))\n"
