def listack(s):
 assert s.isascii() and '\0' not in s
 return 'print: "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r')+'"'
wrap={'listack':listack}
labels={'listack':['Listack','Scheme command queue']}
def register(reg):
 reg('listack','qjs',['--std','--script','/tools/schemethirtytwo/listack.js'],[
 ('1 2 + 3 * print','9'),
 ('1 .+ 2 .* 3 print','9'),
 ('+: 1 2 3 * println','9\n'),
 ('print(*(+(1, 2) 3))','9'),
 ('1 2 3 \\+ dip * print','9'),
 ('true {65 emit} {66 emit} if','A'),
 ('"ab" dup + print','abab'),
 (listack('hi"there\n'),'hi"there\n')],
 'github.com/McChuck05/Listack')
