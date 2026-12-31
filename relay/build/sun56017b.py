from sun56017a import irma
labels={'irma56017':['Irma','Compressed Irma register subset / CPython WASI']}
wrap={'irma56017':irma}
def lines(*args):return ''.join('0'*n+'1' for n in args)
put=lines(1,2,1,0,2,10)
controls=[(irma('Tale'),'Tale'),(lines(7,3,1,1,2,0,0,6,10,0,1,1,10,2,10)+put,'B'),(lines(3,1,1,0,0,0,2,10,0,7,2,10,3,1,2,0,0,0,2,10,1,0,5,10)+put,'Hi')]
bad=[lines(1,1,1,1),lines(1,2,1,0,9,10)]
def register(reg):reg('irma56017','python',['-B','/tools/sun56017b/main.py'],controls,'esolangs.org/w/index.php?title=Irma&oldid=158589')
