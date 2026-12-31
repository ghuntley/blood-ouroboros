
import json
head='■ Relay\n  § static\n    ▶ main\n    • args⦂ String[]\n'
def encode(s):
 assert s.endswith('\n') and '⸨' not in s
 return head+''.join('      System.out.println '+json.dumps(row,ensure_ascii=False)+'\n' for row in s[:-1].split('\n'))
controls=[(head+'      n⦂ int: 6\n      System.out.println "⸨n × 7⸩"\n','42\n'),(head+'      for each i from 2 up to 4\n         System.out.println "#⸨i⸩"\n','#2\n#3\n#4\n'),(head+'      y⦂ int: 12\n      y: y - 3\n      System.out.println "x⸨y⸩"\n','x9\n'),(encode('lineA\nlineB\n'),'lineA\nlineB\n')]
bad=[head+'      System.out.println "⸨bad⸩"',head+'      y: 0']

wrap={'utfool32':encode}
labels={'utfool32':['UTFool','Static main integer expressions and interpolation / CPython WASI']}
def register(reg):
 reg('utfool32','python',['-B','/tools/ivy50632a/main.py'],controls,'rosettacode.org/w/index.php?title=Category:UTFool&oldid=279728')
