def informix4gl(s):
 assert s.endswith('\n') and '\r' not in s
 return 'MAIN\n'+''.join('DISPLAY "'+line.replace('\\','\\\\').replace('"','""')+'"\n' for line in s[:-1].split('\n'))+'END MAIN\n'
wrap={'informix4gl':informix4gl}
labels={'informix4gl':['IBM Informix-4GL','Original scalar MAIN interpreter / CPython WASI']}
controls=[('MAIN\nDEFINE i INTEGER\nLET i = 1\nWHILE i < 4\nDISPLAY i * 7\nLET i = i + 1\nEND WHILE\nEND MAIN\n','7\n14\n21\n'),('MAIN\nDEFINE qty SMALLINT\nLET qty = 2 + 3 * 4\nIF qty = 14 THEN\nDISPLAY "yes"\nELSE\nDISPLAY "no"\nEND IF\nEND MAIN\n','yes\n'),(informix4gl('A "B" \\X\nsecond\n'),'A "B" \\X\nsecond\n')]
def register(reg):
 reg('informix4gl','python',['-B','/tools/orbit59a/run.py'],controls,'publib.boulder.ibm.com/epubs/pdf/7044.pdf')
