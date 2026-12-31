import json
def runiq(s):
 tick=chr(96)
 return '(str.concat '+tick+json.dumps(s).replace(tick,'\\u0060')+tick+')'
wrap={'runiq':runiq}
labels={'runiq':['runiq','Scheme evaluator']}
def register(reg):
 reg('runiq','qjs',['--std','--script','/tools/schemefiftytwo/runiq.js'],[
 ('(* 6 (+ 4 3))','42'),
 ('(str.concat "answer=" (- 50 8))','answer=42'),
 ('(str.lowercase (str.concat "Ab" "C"))','abc'),
 ('(print (str.uppercase "seven"))','SEVEN\n'),
 ('(str.replace-all "aXaX" "X" "bc")','abcabc'),
 (runiq('xx"'+chr(96)+'\\\nyz\n'),'xx"'+chr(96)+'\\\nyz\n')],
 'github.com/matthewtoast/runiq')
