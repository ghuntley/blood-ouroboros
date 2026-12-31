import re
def uyjhmnn(s):
    rows=['USE: STRINGPRINT']
    for x in re.split(r'([{}\n\r\x60])',s):
        if not x:continue
        if len(x)==1 and x in '{}\n\r\x60':
            rows.append('PRINT THE CHARACTER WITH THE ASCII VALUE '+str(ord(x)))
        else:
            rows.append('PRINT THE STRING '+chr(96)*2+x+chr(96)*2)
    return '\n'.join(rows)+'\nEND THIS PROGRAM\n'
wrap={'uyjhmnn':uyjhmnn}
labels={'uyjhmnn':['Uyjhmn n','Truttle1 command interpreter / CPython WASI']}
init='DECLARE THE NEW VARIABLE A\nDECLARE THE NEW VARIABLE B\nOPEN THE VARIABLE B\nASSIGN 7 TO THE OPEN VARIABLE\nOPEN THE VARIABLE A\n'
tests=[
(init+"ASSIGN 6 TO THE OPEN VARIABLE\nMULTIPLY THE OPEN VARIABLE BY B\nPRINT THE OPEN VARIABLE'S VALUE\nEND THIS PROGRAM",'42'),
(init+"DEFINE THE NEW LABEL LOOP\nADD B TO THE OPEN VARIABLE\nJUMP TO LOOP IF A IS EQUAL TO B\nPRINT THE OPEN VARIABLE'S VALUE\nEND THIS PROGRAM",'14'),
(init+"ASSIGN 65 TO THE OPEN VARIABLE\nPRINT THE OPEN VARIABLE'S CHARACTER\nEND THIS PROGRAM",'A'),
(uyjhmnn('a{b}\n'+chr(96)),'a{b}\n'+chr(96))]
def register(reg):
    reg('uyjhmnn','python',['-B','/tools/nova09a/uyjhmn.py'],tests,'esolangs.org/w/index.php?title=Uyjhmn_n&oldid=208608')
