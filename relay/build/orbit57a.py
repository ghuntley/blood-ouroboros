import json
def tina(s):
 assert s.isascii() and '\0' not in s
 return '.zstr MSG '+json.dumps(s)+'\n.cell ptr\nMOV #MSG, ptr\nOUTZI ptr\nHALT\n'
wrap={'tina':tina}
labels={'tina':['Tina','Tina integer ALU and assembler subset / CPython WASI']}
def register(reg):
 reg('tina','python',['-B','/tools/orbit57a/tina.py'],[('.cell n = 5\n.cell p = 1\nrepeat: MUL n,p\nDJNZ n,repeat\nOUTD p','120'),('.cell c=65\n.cell n=3\nagain: OUTB c\nADD #1,c\nSUBNEZ #1,n,again\nEOL','ABC\n'),(tina('a;"b\\c\n'),'a;"b\\c\n')],'esolangs.org/w/index.php?title=Tina&oldid=178651')
