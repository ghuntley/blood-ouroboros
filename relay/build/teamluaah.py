def macchiato(s):
 assert s.endswith('\n')
 text=s[:-1].replace(chr(92),r'\x5c').replace('"',r'\x22').replace('\n',r'\x0a').replace('\r',r'\x0d')
 return '(defn send (x) (console:log x)) (let (text "'+text+'") (send text))\n'
wrap={'macchiato':macchiato}
labels={'macchiato':['Macchiato','tamamu/macchiato']}
def register(reg):
 reg('macchiato','lua',['/tools/teamluaah/macchiato.lua'],[('(defn inc (n) (+ n 1)) (console:log (* 6 6#inc))','42\n'),('(doseq (i (range 2 5)) (console:log (if (zero? (mod i 2)) i "odd")))','2\nodd\n4\n'),('(console:log (nth (list "a" "b") 1))','b\n'),(macchiato('abc\n'),'abc\n')],'github.com/tamamu/macchiato')
