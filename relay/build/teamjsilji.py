def listmachine(s):
 return '(def text "'+s.replace('\\','\\\\').replace('"','\\"')+'")\ntext\n'
wrap={'listmachine':listmachine}
labels={'listmachine':['List Machine','@peacefulbit/list-machine 0.5.2 / QuickJS']}
def register(reg):
 reg('listmachine','qjs',['--std','--script','/tools/teamjsilji-listmachine.js'],[('def two (lambda [x] (* 2 x))\ntwo 21','42'),("def lst (list 1 2 3)\ncar (cdr lst)",'2')],'www.npmjs.com/package/@peacefulbit/list-machine/v/0.5.2')
