def encode(s):
    return "Bimo rolls out\n"+"\nBimo spins \"'\"\n".join("Bimo spins '"+p+"'" for p in s.split("'"))
wrap={'bimoroast':encode}
labels={'bimoroast':['Bimo roasting language','Bimo variable, array and structured control interpreter / CPython WASI']}
controls=[
('Bimo rolls x\nBimo spins 3\nBimo makes the world so sweet while x is better than 0\nBimo rolls out\nBimo spins x\nWith the bouncing small x and 1 in x\nBimo!','321'),
('Bimo rolls a\nWith the bouncing large 6 and 7\nSmiles and laughs and always wins 3.\nBimo rolls out\nSmiles and laughs and always wins 3','42'),
('Bimo rolls out\nBimo makes the world so sweet if 2 is like 1\nBimo spins 4\nBimo!\nBimo spins "yes"','yes'),
(encode('a "x"\n\'!'), 'a "x"\n\'!')]
def register(reg):
 reg('bimoroast','python',['-B','/tools/comet34c/run.py'],controls,'esolangs.org/w/index.php?title=Bimo_roasting_language&oldid=183864')
