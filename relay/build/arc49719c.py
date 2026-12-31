import json
def enc(s):return 'Pwint '+json.dumps(s)+' to the scween.\n'
wrap={'engwish19':enc}
labels={'engwish19':['Engwish','Imperative Engwish sentences, nested loops and integer bindings / CPython WASI']}
controls=[(enc('Hewwo, wowwd!'),'Hewwo, wowwd!'),('Wet [x] equaw 3. Whiwe x is mowe than 0: Pwint x. Subtwact 1 fwom x. Wetuwn to the stawt of the whiwe woop.','321'),('Wet [a] equaw 9. Subtwact 4 fwom a. Pwint with a newwine a.','5\n'),('Pwint with a newwine "abc".','abc\n')]
reject='Wet [r] equaw 2.'
def register(reg):reg('engwish19','python',['-B','/tools/arc49719c/main.py'],controls,'esolangs.org/wiki/Engwish')
