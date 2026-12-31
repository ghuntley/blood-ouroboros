import json
def tbf22(s):return 'moveto '+json.dumps(s)+'; print;'
def floppy22(s):
 assert '”' not in s and "\n" not in s
 return 'Insert disk into drive A and press any key\nWRITE “'+s+'” diska.txt\nREAD diska.txt'
def tenglish22(s):return "print "+json.dumps(s).replace("}",r"\u007d")
def asciiat22(s):
 assert '}' not in s
 return 'o{'+s+'}'
def punkt22(s):
 assert '”' not in s and "\n" not in s
 return ":‘0’”"+s[::-1].replace("__ELBAT_TRESNI__","__INSERT_TABLE__")+"”[.];"
def holeq22(s):
 assert '\n' not in s
 return '?[^['+json.dumps(s[::-1].replace("__ELBAT_TRESNI__","__INSERT_TABLE__"))+']]'
wrap={f.__name__:f for f in (tenglish22,floppy22,tbf22,asciiat22,punkt22,holeq22)}
labels={
 'tenglish22':['Tenglish','Declared variables, arithmetic and concatenation / CPython WASI'],
 'floppy22':['💾','Virtual disk creation, append and rendering / CPython WASI'],
 'tbf22':['Tbf','Tape identifiers, operations and string literals / CPython WASI'],
 'asciiat22':['ASCII @','Prefix arithmetic, conditionals and vectors / CPython WASI'],
 'punkt22':['Punktuation','Directional stack, arithmetic and loops / CPython WASI'],
 'holeq22':['🕳️Q9+','Accumulator, counted blocks, string reversal and output / CPython WASI']}
make='make new variable called x\nx is 6\n'
disk='Insert disk into drive A and press any key\n'
write='WRITE “hi” diska.txt\n'
read='READ diska.txt'
tests={
'tenglish22':[(make+'x is x multiply 7\nprint x','42'),(make+'print x modulo 4','2'),(make+'x is x concat "xyz"\nprint x\ni love wikipedia\nprint 9','6xyz')],
'floppy22':[(disk+write+write+read,'hihi'),(disk+write+disk+'WRITE “A” diska.txt\n'+read,'A'),(disk+write+'Insert disk demo into drive B and press any key\nWRITE “!” demob.txt\n'+read+'\nREAD demob.txt','hi!')],
'tbf22':[('moveto count; add 64; inc; put;','A'),('moveto "B"; dec; print;','A'),('moveto x; add 71; moveto y; store X; sub 2; put;','E')],
'asciiat22':[('O*67','42'),('?0o{bad}o*{ab}3','ababab'),('O!{Az}','187')],
'punkt22':[(':‘6 7’*,;','42'),(':‘0’”ba”[.];','ab'),(':v\n >‘8 3’-,;','5')],
'holeq22':[('++++?[a]','4'),('3{+?[a]}','123'),('?[^["stressed"]]','desserts')]}
bad={'tenglish22':'print x','floppy22':read,'tbf22':'moveto 5; jump;','asciiat22':'O+1','punkt22':':+;','holeq22':'?[a'}
def register(reg):
 from urllib.parse import quote
 for k,(name,_) in labels.items():
  reg(k,'python',['-B','/tools/ivy50622a/'+k+'.py'],tests[k],'esolangs.org/wiki/'+quote(name.replace(' ','_')))
