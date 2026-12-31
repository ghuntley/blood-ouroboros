def armlite(s):
 assert s.isascii() and '\r' not in s and '\0' not in s
 return 'MOV R0, #msg\nSTR R0, .WriteString\nHALT\nmsg: .ASCIZ "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"\n'
wrap={'armlite':armlite}
labels={'armlite':['ARMLite','Original ARMlite assembler and VM / CPython WASI']}
controls=[('MOV R1, #65\nloop: STR R1, .WriteChar\nADD R1, R1, #1\nCMP R1, #68\nBLT loop\nHALT\n','ABC'),('MOV R2, #data\nLDRB R3, [R2]\nBL up\nSTR R2, .WriteString\nHALT\nup: SUB R3, R3, #32\nSTRB R3, [R2]\nRET\ndata: .ASCIZ "abc"\n','Abc'),(armlite('a "b"\\x\n'),'a "b"\\x\n')]
negative='MOV R0, #missing\nHALT\n'
def register(reg):
 reg('armlite','python',['-B','/tools/comet52c/run.py'],controls,'esolangs.org/wiki/ARMLite')
