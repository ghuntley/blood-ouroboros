def emit(s):
 assert s.endswith('\n') and '\r' not in s and s.isascii()
 return ''.join('print "'+v.replace('"','""')+'"\n' for v in s[:-1].split('\n'))
labels={'tiko':['Tiko','Independent Tiko typed loop and scalar PRINT subset / CPython WASI']}
wrap={'tiko':emit}
controls=[('dim as int64 total\nfor i as int32 = 1 to 9 step 2\ntotal += i\nnext\nprint "odd=" & total','odd=25\n'),('for i as int32 = 1 to 3\nprint "n=" & i\nnext','n=1\nn=2\nn=3\n'),('dim as int32 a = 4\na = a*5\nprint "a=" & a','a=20\n'),(emit('a\nq"q\n'),'a\nq"q\n')]
def register(reg):reg('tiko','python',['-B','/tools/spire48614f/tiko.py'],controls,'rosettacode.org/wiki/100_doors#Tiko')
