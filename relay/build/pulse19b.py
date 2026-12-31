header='&TRACE OFF\n'
def encode(s):
    assert s.isascii() and s.endswith('\n') and '\r' not in s
    return header+'&BEGPRINT '+str(s.count('\n'))+'\n'+s+'&EXIT 0\n'
wrap={'exec2':encode}
labels={'exec2':['EXEC 2','CMS console and control statement subset / CPython WASI']}
controls=[
 (header+'&X = 6 * 7\n&TYPE &X\n','42\n'),
 (header+'&N = 3\n-LOOP &PRINT &N\n&N = &N - 1\n&IF &N > 0 &GOTO -LOOP\n&EXIT 0\n','3\n2\n1\n'),
 (header+'&V = MSG\n&BEGTYPE 1 4\n&V   XYZ\n&PRINT &V\n','&V  \nMSG\n'),
 (encode('a  b\n\n'),'a  b\n\n')]
reject=header+'&BEGPRINT 2\nonly one\n'
def register(reg):reg('exec2','python',['-B','/tools/pulse19b/exec2.py'],controls,'publibfp.boulder.ibm.com/epubs/pdf/hcsk1b11.pdf')
