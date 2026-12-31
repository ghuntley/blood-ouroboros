import json
def mastermind(s):
 assert s.isascii() and all(c in '\t\n\r' or ' '<=c<='~' for c in s)
 return 'output '+json.dumps(s)+';\n'
wrap={'mastermind':mastermind}
labels={'mastermind':['Mastermind','Mastermind 8-bit cell interpreter / CPython WASI']}
tests=[("cell i; drain 10 into i { output '0'+i; }\n",'0123456789'),('cell a[3]="cat"; a[1]+=20; output *a;\n','cut'),("cell n=3; copy n { output 'X'; } while n { output n+48; n-=1; }\n",'XXX321'),("cell z=255; z+=1; if not z { output 'A'; } else { output 66; }\n",'A'),(mastermind('abc"xyz\\d\n'),'abc"xyz\\d\n')]
def register(reg):
 reg('mastermind','python',['-B','/tools/orbit09c/mind.py'],tests,'esolangs.org/wiki/Mastermind')
