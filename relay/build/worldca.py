def body(s):
 return 'func main()\nfdef main()\n{\n'+s+'\nreturn 0\n}\n'
class Gwd(str):pass
def gwd(s):
 assert s.endswith('\n') and not set('"\t\\%\r\n').intersection(s[:-1])
 item=Gwd(body('print "'+s[:-1]+'"'))
 item.target=s.target
 return item
def kimchi(s):
 import teamrustnw
 k=teamrustnw.kimchi(s)
 assert k.startswith('print ') and k.endswith('\n')
 return r'print `func main()\nfdef main()\n{\nprint \u0022`+'+k[6:-1]+r'+`\u0022\nreturn 0\n}`'+'\n'
wrap={'gwd':gwd}
labels={'gwd':['GWD','snayaksnayak/gwd']}
def register(reg):
 reg('gwd','worldcagwd',[],[(body('print "hello"'),'hello\n'),(body('int x\nx = 6 * 7\nprint x'),'42\n'),(body('int x\nx = 3\nwhile x > 0 repeat\nprint x\nx = x - 1\nendwhile'),'3\n2\n1\n')],'github.com/snayaksnayak/gwd')
