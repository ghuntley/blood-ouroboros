from teamrustp import D,Generated
from teamrustl import tern
def value(c):
 return str(1+int(''.join(f'{ord(x):08b}' for x in tern(c))[::-1],2))
vals=[value(chr(i)) for i in range(128)]
def part(s,k,tail):
 return ''.join(f'{i}GOTO0WITH{vals[ord(c)]}\n{i}GOTO{i+1}\n' for i,c in enumerate(s,k))+f'{k+len(s)}GOTO{tail}\n'
def expand(d):return part(d,1000000,90000000)
def goto10(s):
 a,b=s.target.split(D)
 assert len(a)<999989
 item=str.__new__(Generated,part(a,10,1000000)+D+part(b,90000000,99999999))
 item.target=s.target
 return item
def janet(item):
 a,b=item.target.split(D)
 assert '`' not in item.target
 return '''(def t @[])(for x 0 128 (var r 0)(for i 0 8 (set r (+ (* 2 r)(band 1 (brshift x i)))))(array/push t (string "GOTO0WITH" (case x '''+' '.join(f'{i} "{vals[i]}"' for i in (48,49,50))+''' (+ 8650877 (* r 256))) (string/from-bytes 10))))(defn p [s j k] (var i j)(def b @"")(each x (string/bytes s) (def a (string i))(++ i)(buffer/push-string b a (t x) a "GOTO" (string i) (string/from-bytes 10)))(prin b i "GOTO" k (string/from-bytes 10)))(p `'''+a+'''` 10 1000000)(p `'''+D+'''` 1000000 90000000)(p `'''+b+'''` 90000000 99999999)'''
wrap={'goto10':goto10,'janet':janet}
labels={'goto10':['GOTO 10','Ouroboros Rust']}
def register(reg):
 reg('goto10','teamrustaz',['goto10'],[('10 GOTO 0 WITH 131\n','A'),('10GOTO20WITH4\n20GOTO0WITHN(10)*16+3\n20GOTO30WITH1\n30GOTO0\n','B')],'github.com/qpliu/esolang/tree/master/goto10')
