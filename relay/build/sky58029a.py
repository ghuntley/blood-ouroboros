"""Finite CSOT commands generate the separators of Deskin numeric programs."""
import ivy50626a as lib
D=lib.D
class Text(str):pass
def field(d):return lib.field(d,'deskin26').replace(' ','k')
def cs(s):
 t=Text(s.replace(' ','k'))
 t.payload=s.payload
 return t
def pre(s):
 # Reuse the literal rules of Precognition, then convert spaces to k.
 return ' '+chr(30)+'k'+chr(29)*2+lib.precog(s)
wrap={'csot29':cs}
name='CSOT'
rev=205101
labels={'csot29':[name,'Finite command strings, digits and FizzBuzz / CPython WASI']}
tests=[('gki','Hello! Hi!'),('cxdvq42','d\tc\nq42'),('hk7','Hello, world! 7'),('f','\n'.join(('Fizz'*(i%3==0)+'Buzz'*(i%5==0)) or str(i) for i in range(1,101)))]
bad='~'
def register(reg):reg('csot29','python',['-B','/tools/sky58029a/csot29.py'],tests,'esolangs.org/w/index.php?title=CSOT&oldid=205101')
