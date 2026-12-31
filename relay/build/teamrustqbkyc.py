import re
def qbkyc(s):
 assert '\r' not in s and s
 fields=[('CHR$('+str(ord(c))+')') if c in ('"', '\n') else '"'+c+'"' for c in re.findall('[^"\n]+|["\n]',s)]
 return 'SELECT CASE 1\nCASE 1 TO 3\nPRINT '+';'.join(fields)+';\nEND SELECT\n'
wrap={'qbkyc':qbkyc}
labels={'qbkyc':['QBasic (Basalt)','wellkyc/basalt']}
def register(reg):
 reg('qbkyc','teamrustqbkyc',[],[('SELECT CASE 7\nCASE 6 TO 9\nPRINT "ok"\nEND SELECT\n','ok\n'),('PRINT STRING$(3, 65);CHR$(66)\n','AAAB\n'),('FUNCTION area(w,h)\narea=w*h\nEND FUNCTION\nPRINT area(6,7)\n','42\n')],'github.com/wellkyc/basalt')
