def encode(s):
    return '0 PRINT "' + s.replace('"','";:PRINT chr$34;:PRINT "')+'";\n'
wrap={'kinetosis':encode}
labels={'kinetosis':['Kinetosis','Dynamic line numbers and arrays / CPython WASI']}
tests=[
 ('0 LET a%=7:LET a%(a% + 1)=(a%*6)\n3 PRINT a%(8)','42\n'),
 ('0 REM initial tie suppresses first line\nx% PRINT "B";\n1 LET x% = 3\n2 PRINT "A";\n4 PRINT "C";','ABC'),
 ('0 LET n%=3\nn% PRINT n%;: LET n%=10\n5 PRINT "skipped"\n11 PRINT "done"','3done\n'),
 ('3 PRINT ((0-5)/2):PRINT (2/0)','-3\n0\n'),
 ('2 PRINT chr$65;:PRINT byte$66;:END:PRINT 0','AB'),
 ('1 PRINT x%(999)\n1 PRINT 333\n0 REM skip: PRINT 12','0\n'),
 ('0 LET n%=3\n1 PRINT n%;:LET n%=(n%-1)\n(2*(n%/n%)) LET n%=n%','3'),
 (encode('A"\n:B\n'),'A"\n:B\n')]
def register(reg):
    reg('kinetosis','python',['-B','/tools/nova28b/kinetosis.py'],tests,'gist.github.com/quickdudley/5db00b97e33ec9405a013bd5e1aa3dc8/2d8e32599ba30f175e28b623b37c43f82e05b4af')
bad=['0 LET x=3','1 PRINT (2+3','2 UNDEFINED 9']
