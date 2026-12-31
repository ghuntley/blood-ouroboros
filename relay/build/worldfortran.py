"""Beliavsky/rfortran browser WASI interpreter. No source rewriting in the driver."""
def fortran(s):
    if not s.endswith('\n') or not s.isascii() or '\r' in s:
        raise ValueError('Fortran wrapper needs LF-terminated ASCII')
    return 'program relay\n'+''.join("write(*,'(A)') '"+line.replace("'","''")+"'\n" for line in s[:-1].split('\n'))+'end program relay\n'
wrap={'fortran':fortran}
labels={'fortran':['Fortran','rfortran (WASI interpreter)']}
def register(reg):
    reg('fortran','worldfortran',[],[
        ('program demo\ninteger i,n\nn=0\ndo i=1,6\n n=n+7\nend do\nwrite(*,\'(I2)\') n\nend program demo\n','42\n'),
        ("      PROGRAM DEMO\n      WRITE(*,100) 9*8\n  100 FORMAT(I2)\n      END\n",'72\n'),
        (fortran("foo's\nbar\n"),"foo's\nbar\n")],
        'github.com/Beliavsky/rfortran/tree/d494b1396a887cb781a0f1b4f0cd34b51c27bde6')
