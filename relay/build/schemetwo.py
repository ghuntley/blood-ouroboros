def nock(s):
 return '#n[0 1 "'+s.replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')+'"]\n'
wrap={'nock':nock}
labels={'nock':['Nock','cl-nock / JSCL']}
def register(reg):
 reg('nock','qjs',['--std','--script','/tools/schemetwo/nock.js'],[
  ('#n[41 4 0 1]','42'),
  ('#n[[6 7] 0 3]','7'),
  ('#n[3 [8 [1 0] 8 [1 6 [5 [0 7] 4 0 6] [0 6] 9 2 [0 2] [4 0 6] 0 7] 9 2 0 1]]','2')],
  'github.com/mahirvaluj/cl-nock/tree/9b7c093cf6f0fd7ea7b962d55e049829bff29b4a')
