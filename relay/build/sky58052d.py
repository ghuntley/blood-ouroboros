def quote(t):
 return '"'+t.translate({i:'&%o&'%i for i in [34,38,127]+list(range(32))})+'"'
def stoic(t):
 if not hasattr(t,'orig'):return quote(t)+' MSG\n'
 return '''DECIMAL
'P : 43 TYO ;
'M : 45 TYO ;
'R : 126 TYO ;
'SEND : DUP ABS SWAP LTZ IF DUP ( M ) 46 TYO ( P ) ELSE DUP ( P ) 46 TYO ( M ) THEN ;
52 ( P ) R 98 ( P ) R
'''+quote(t.orig)+''' COUNT 0 DO DUP I + B@ DUP 75 LT IF 52 - SEND ELSE R 98 - SEND R THEN LOOP DROP
'''
wrap={'stoic52':stoic}
labels={'stoic52':['STOIC','Stack arithmetic, string memory, colon words, I/O and loops / CPython WASI']}
controls=[("'TWICE : DUP + ; 21 TWICE =", '42 '),('5 0 DO I = LOOP','0 1 2 3 4 '),('2 ( "ab&41&" MSG )','ab!ab!'),('"CAB" COUNT 0 DO DUP I + B@ 65 LT IF 63 ELSE DUP I + B@ THEN TYO LOOP DROP','CAB')]
negative='3 0 DO I ='
def register(reg):reg('stoic52','python',['-B','/tools/sky58052d/run.py'],controls,'github.com/tendai22/stoic_8080')
