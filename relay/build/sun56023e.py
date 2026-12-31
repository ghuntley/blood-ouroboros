def encode(s):
 lit=s.translate({34:r'\042',92:r'\134',10:r'\n',9:r'\t'})
 return 'instr report() { printf("%s","'+lit+'"); }'
controls=[('instr foo() { ivar n; n = 6 * 7; printf("n=%g", n); }','n=42'),('instr gain() { ivar a; a=5; a=(a+1)/4; printf("%s%f","gain ",a); }','gain 1.500000'),('instr echo() {printf("hello\\n");printf("%% %g",4-2*1);}','hello\n% 2'),(encode('He said "yes"'),'He said "yes"')]
bad='instr bad() {printf("%g",unknown);}'
# registered
wrap={'saol23':encode}
labels={'saol23':['SAOL','SAOL instrument initialization, scalar i-rate expressions and sfront printf subset / CPython WASI']}
def register(reg):reg('saol23',"python",["-B","/tools/sun56023e.py"],controls,'john-lazzaro.github.io/sa/book/special/debug/index.html')
