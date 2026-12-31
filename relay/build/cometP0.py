def emit(s):
 s=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return '(writestr! "'+s+'")\n'
wrap={'concurr':emit}
labels={'concurr':['ConCurr','Curried ConCurr calls and lexical blocks / CPython WASI']}
bad=[b'(writestr! "oops"',b'(missing 1)',b'(let \\a 2 [writestr! b])']
controls=[
 (r'(let \x "Go" [writestr! (strcat x x)])','GoGo'),
 (r'(let \f (lambda \s [strcat s "!"]) [writestr! (:f "hey")])','hey!'),
 (r'(global \ten (+ 10)) (= (ten 2) 12 [writestr! "yes"] [unknown])','yes'),
 (r'(writestr! (l (r {"red" "blue"})))','blue'),
 (r'(let \x "A" : let \f (lambda \y [strcat x y]) : writestr! (:f "B"))','AB'),
 (r'(writestr! $strcat "a" "b")','ab'),
 (emit('hi"there\\path\n'),'hi"there\\path\n')]
def register(reg):
 reg('concurr','python',['-B','/tools/cometP0/concurr.py'],controls,'codeberg.org/Wezl/ConCurr/src/commit/22c5242bfe500ba531b6f3808ec60af1f0e74386')
