def dax(s):
 return 'EVALUATE ROW("text","'+s.replace('"','""').replace('\n','"&UNICHAR(10)&"')+'")\n'
def pli(s):
 assert s.isascii()
 return "RUNNER: PROC OPTIONS(MAIN); PUT EDIT ('"+s.replace("'","''").replace('\n',"'||'0A'X||'")+"') (A); END RUNNER;\n"
labels={'dax':['DAX','DAX EVALUATE ROW subset / QuickJS'],'pli':['PL/I','PL/I stream EDIT subset / QuickJS']}
wrap={'dax':dax,'pli':pli}
tests={'dax':[('EVALUATE VAR n = 7 RETURN ROW("x", n*6)','42'),('EVALUATE ROW("x", IF(LEN("abc")=3,UPPER(REPT("ab",2)),"bad"))','ABAB'),('EVALUATE ROW("a",1+2*3,"b",MID("Rex",2,2))','7\tex')],
'pli':[('M: PROC; DCL N FIXED BIN; N=2+5*8; PUT EDIT(N)(F(3)); END M;',' 42'),("M: PROC; PUT EDIT(SUBSTR('abcdef',2,3)||'!')(A); END;",'bcd!'),("M: PROC; PUT EDIT('Hi',INDEX('abc','c'))(A(4),F(1)); END;",'Hi  3')]}
def register(reg):
 for k,ref in [('dax','learn.microsoft.com/en-us/dax/dax-queries'),('pli','www.ibm.com/docs/en/SSY2V3_6.1/pdf/lrm.pdf')]:
  reg(k,'qjs',['--std','--script','/tools/atlas33a.js',k],tests[k],ref)
