import json
D='__INSERT_TABLE__'
def emit(s):
 a,b=[z.encode() for z in s.split(D)]
 def array(k,z):return 'STRING .%s[0:%d] := [%s]; '%(k,len(z)-1,','.join(map(str,z)))
 return 'PROC send MAIN; BEGIN '+array('a',a)+array('b',b)+'CALL WRITE(1,a,$OCCURS(a)); CALL WRITE(1,"'+D+'); CALL WRITE(1,b,$OCCURS(b)); END;\n'
wrap={'tal48':emit}
labels={'tal48':['Transaction Application Language','Tandem TAL procedure, byte arrays and WRITE subset / qjs']}
def register(reg):
 reg('tal48','qjs',['--std', '--script', '/tools/spr52048f.js'],controls,'support.hpe.com/hpesc/public/api/document/c02133238')
controls=[('PROC hello MAIN; BEGIN INT n := 2; n := n * 2; CALL WRITE(1,"abcdef",n); END;', 'abcd'), ('PROC hello MAIN; BEGIN STRING .b[0:2] := [65,66,67]; CALL WRITE(1,b,$OCCURS(b)); END;', 'ABC'), ('PROC hello MAIN; BEGIN CALL WRITE(1,"hi",1+1); CALL WRITE(1,"!",1); END;', 'hi!')]
negative='PROC hello MAIN; BEGIN CALL WRITE(1,"a",4); END;'
