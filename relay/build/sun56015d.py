import teamjsfe,teamjsac
D='__INSERT_TABLE__'
head='0,-;0,->1'
end=',-\n'
def letters(s):
 return s.translate({i:'-"'+chr(i)+'"-4-6' for i in range(128)})
class Program(str):pass
def emit(s):
 assert s.isascii() and '\0' not in s
 t=Program(head+D.join(map(letters,s.split(D)))+end)
 t.raw=s
 return t
def table(d):return letters(teamjsac.expand(d))
def hydro(t):
 old=teamjsfe.hydro(t.raw)
 start,body=old.split("console.log(",1)
 assert body.endswith(")\n")
 return start+"console.log('0,-;0,->1-\\x22'+("+body[:-2]+").split('').join('\\x22-4-6-\\x22')+'\\x22-4-6-\\x22\\x0a\\x22-4-6,-')\n"
wrap={'andrei15':emit}
prior={'hydro':hydro}
labels={'andrei15':['Andrei Machine 9000','Linear path rewrites and output traversal / C WASI']}
def register(reg):
 reg('andrei15','sun56015d',[],[('0,-;0,->1-"H"-4-6-"i"-4','Hi'),('0-6,-;0-6,->1-"A"-2-4,-','B'),('0,-;0,->0-"C"-4,-;0-"C"-4,->1-2-4,-','CD')],'esolangs.org/w/index.php?title=Andrei_Machine_9000&oldid=141687')
