def dafny(s):
    assert '\r' not in s
    return 'method Main() { var payload := @"'+s.replace('"','""')+'"; print payload; }\n'
wrap={'dafny':dafny}
labels={'dafny':['Dafny','Original executable subset / QuickJS (no verification)']}
tests=[
    ('method Main(){var a,b := 6,7; a,b := b,a; print a,":",a*b;}','7:42'),
    ('method Main(){var n := 4; while n > 0 {if n % 2 == 0 {print n;} n := n-1;}}','42'),
    ('method Main(){print -5 / 2,":",-5 % 2,"\\n";}','-3:1\n'),
    (dafny('A "quote"\nnext\\line\n'),'A "quote"\nnext\\line\n')]
def register(reg):
    reg('dafny','qjs',['--std','--script','/tools/wndafny.js'],tests,'dafny.org/v4.11.0/DafnyRef/DafnyRef')
