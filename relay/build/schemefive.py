def marthue(s):
 return '#(((:M) #(("" "'+s.replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')+'" :O :N))))\n'
wrap={'marthue':marthue}
labels={'marthue':['Marthue','Local Scheme / Markov mode']}
def register(reg):
 reg('marthue','qjs',['--std','--script','/tools/schemefive/marthue.js'],[
  ('#(((:M) #(("" "aaa" :N))) ((:M) #(("aa" "b") ("ba" "42" :O))))','42'),
  ('#(((:M) #(("" "aba" :N))) ((:B) #(("a" "x" :N))) ((:M) #(("abx" "right" :O))))','right'),
  ('#(((:M) #(("" "ab" :N))) ((:M) #(("a" "A" :O) ("b" "B" :O))))','AB')],
  'github.com/yoelmatveyev/marthue/tree/dd51402a262bdbead6a232c479697a6b0de08394')
