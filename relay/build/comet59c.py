def minim(s):
    assert s.isascii() and '\0' not in s and len(s)<8388607
    text=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
    return '[0]=1. [1:]="'+text+'". _> 1. $< [[0]++]. _< ?[[0]]. _> 0.\n'
wrap={'minim':minim}
labels={'minim':['Minim','Numeric tape, ranges and computed jumps / CPython WASI']}
tests=[
 ('[5]=7. [1]=5. #<i [[1]] * 6.','42'),
 ('[2:]="abc". $< [4]. $< [2].','ca'),
 ('[0]=3. _> 1. #<i [0]--. _< ?[0].','321'),
 ("_^ 1. $< 'A'. $< 'B'.",'B'),
 (minim('A\\b"\nZ'), 'A\\b"\nZ')]
def register(reg):
    reg('minim','python',['-B','/tools/comet59c/minim.py'],tests,'esolangs.org/w/index.php?title=Minim&oldid=197889')
