def maxima(s):
    return 'printf(true,"~a","'+s.replace('\\','\\\\').replace('"','\\"')+'")$\n'
wrap={'maxima':maxima}
labels={'maxima':['Maxima','Independent Maxima batch subset / CPython WASI']}
tests=[
    ('printf(true, "R~dD~d~%", 2, 2)$','R2D2\n'),
    ('f(x):=x^2+1$ n:4$ printf(true,"~d ~d",sum(f(i),i,1,n),product(i,i,1,n))$','34 24'),
    ('printf(true,"~a ~d ~~ ~d",1/2+1/3,5!-2^3,mod(-7,3))$','5/6 112 ~ 2'),
    ('s:printf(false,"~a ~d","ok",gcd(36,24))$ printf(true,"~a",sconcat(s,"!"))$','ok 12!'),
    (maxima('a"b\\c\n~%$'), 'a"b\\c\n~%$')]
def register(reg):
    reg('maxima','python',['-B','/tools/worldforty/maxima.py'],tests,'maxima.sourceforge.io/')
