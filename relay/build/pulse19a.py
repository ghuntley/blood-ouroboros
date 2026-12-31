job="//JOB1 JOB 1,'BATCH'\n"
def copy(name,data,dest='SYSOUT=*',cond=''):
    return '//'+name+' EXEC PGM=IEBGENER'+cond+'\n//SYSPRINT DD DUMMY\n//SYSIN DD DUMMY\n//SYSUT2 DD '+dest+'\n//SYSUT1 DD '+data
def encode(s):
    assert s.isascii() and s.endswith('\n') and not any(l.startswith(('/*','//')) for l in s.splitlines())
    return job+copy('PRINT','*\n'+s+'/*\n')+'//\n'
wrap={'jcl19':encode}
labels={'jcl19':['JCL','Job, EXEC and DD interpreter with IEBGENER / CPython WASI']}
controls=[
 (job+'//PRE EXEC PGM=IEFBR14\n'+copy('SKIP','*\nwrong\n/*\n',cond=',COND=(0,EQ)')+copy('OK','*\nright\n/*\n'),'right\n'),
 (job+copy('STORE','*\nX\nY\n/*\n','DSN=TEST.DAT,DISP=(NEW,CATLG,DELETE)')+copy('READ','DSN=TEST.DAT,DISP=SHR\n'),'X\nY\n'),
 (job+copy('SINK','*\nignored\n/*\n','DUMMY')+copy('SEND','*\nvisible\n/*\n'),'visible\n'),
 (encode('one\ntwo\n'),'one\ntwo\n')]
reject=job+'//BAD EXEC PGM=MISSING\n'
def register(reg):reg('jcl19','python',['-B','/tools/pulse19a/jcl.py'],controls,'www.ibm.com/docs/zosbasics/com.ibm.zos.zjcl/zjcl_book.pdf')
