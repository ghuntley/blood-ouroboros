def wc(s):
 assert not set('@"\n()')&set(s)
 return '1 SET @1 TO 1 IF @1 < 2 THEN PRINT "'+s+'"|'
wrap={'wcsky47':wc}
labels={'wcsky47':['WRITEACOURSE','Lesson counters, tests, jumps and typewriter output / CPython WASI']}
negative='5 ADD 2 TO @5 PRINT "@5"|'
def register(reg):
 reg('wcsky47','python',['-B','/tools/sky58047e/wc.py'],[
 ('1 SET @8 TO 5 PRINT "VALUE @8"|','VALUE 5'),
 ('2 SET @1 TO 48 SUBTRACT 6 FROM @1 PRINT "@1"|','42'),
 ('1 SET @1 TO 0|\n2 ADD 1 TO @1 PRINT "@1" IF @1 < 3 THEN GO TO 2|','123'),
 ('1 SET @1 TO 3 IF @1 < 3 THEN PRINT "bad"|\n2 PRINT "done"|','done')
 ],'bitsavers.org/pdf/afips/1968-12_%2333_Part_2.pdf#page=9')
