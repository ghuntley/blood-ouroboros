import json
def encode(s):
    assert s.isascii() and '\0' not in s
    return '.ORIG x3000\nLEA R0,MSG\nPUTS\nHALT\nMSG .STRINGZ '+json.dumps(s)+'\n.END\n'
wrap={'lc3asm19':encode}
labels={'lc3asm19':['LC-3','Assembly interpreter with 16-bit arithmetic and extended strings / CPython WASI']}
controls=[
 ('.ORIG x3000\nLD R0,LETTER\nADD R1,R1,#3\nLOOP OUT\nADD R0,R0,#1\nADD R1,R1,#-1\nBRp LOOP\nHALT\nLETTER .FILL #65\n.END','ABC'),
 ('.ORIG x3000\nLEA R2,NUM\nLDR R0,R2,#0\nADD R0,R0,#7\nOUT\nHALT\nNUM .FILL #48\n.END','7'),
 ('.ORIG x3000\nLD R0,NEG\nNOT R0,R0\nTRAP x21\nTRAP x25\nNEG .FILL #-34\n.END','!'),
 (encode('Hi "x"\\sample\n'),'Hi "x"\\sample\n')]
reject='.ORIG x3000\nADD R9,R0,#1\nHALT\n.END'
def register(reg):reg('lc3asm19','python',['-B','/tools/spire48619c/lc.py'],controls,'www.cs.unca.edu/~brock/classes/Spring2009/ece109/Lectures/AssemblerActions.html')
