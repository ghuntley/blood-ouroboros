import json
def program(body):return '<- "stdlib";\n<- "iolib";\nmain : () / ($1(iosys) |- $2(++));\nmain = [x,y] '+body+';\n-> main;\n'
def encode(s):return program('cut '+json.dumps(s)+' [z] outtext x z y')
controls=[(program('cut 64 [n] cut ([k] succ n k) [r] outbyte x r y'),'A'),(program('cut 0x5a [a] outbyte x a y'),'Z'),(program('cut "am" [p] cut 83 [n] cut ([k] cons n p k) [s] outtext x s y'),'Sam'),(encode('a"b\n'),'a"b\n')]
bad=program('cut 42 [z] outtext x z y')
# registered
wrap={'gentzen':encode}
labels={'gentzen':['Gentzen','Gentzen main proofs with cut, binders, succ, cons, init and text or byte output subset / CPython WASI']}
def register(reg):reg('gentzen',"python",["-B","/tools/arc49723e.py"],controls,'esolangs.org/w/index.php?title=Gentzen&oldid=39903')
