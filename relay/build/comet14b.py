def program(code):return '**free\n'+code+'\nreturn;\n'
def emit(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s and '\0' not in s
 return program("dcl-pr puts int(10) extproc('puts'); arg pointer value options(*string); end-pr;\ndcl-s text varchar(16000000); text = '"+s[:-1].replace("'","''")+"'; puts(text);")
labels={'rpgle':['RPGLE','Independent free-form ILE RPG scalar interpreter / CPython WASI']}
wrap={'rpgle':emit}
controls=[
 (program('dcl-s n int(10) inz(1); dow n <= 3; dsply %char(n); n = n + 1; enddo;'),'1\n2\n3\n'),
 (program("dcl-s s varchar(15) inz('hello'); if %len(s) = 5; dsply %upper(%subst(s:2:3)); endif;"),'ELL\n'),
 (program("dcl-s x int(10); x = 7 * 6; dsply %char(x);"),'42\n'),
 (program("dcl-s txt varchar(24); txt = 'one ' + 'two'; dsply txt;"),'one two\n'),
 (emit("it's ok; abc\n"),"it's ok; abc\n")]
def register(reg):reg('rpgle','python',['-B','/tools/comet14b/rpg.py'],controls,'www.ibm.com/support/pages/node/1117461')
