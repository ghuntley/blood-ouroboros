import json
def jug(s):
    assert s.isascii()
    return 'jug(0,1); jug(1,1); pour(fill(0),1); if_empty(0){echo('+json.dumps(s)+');}\n'
wrap={'jug':jug}
labels={'jug':['Jug','Water jug interpreter subset / CPython WASI']}
tests=[
 ('jug(0,7);jug(1,2);echo(pour(fill(0),1)&":"&volume(0));','2:5'),
 ('jug(0,6);jug(1,7);jug(2,1);jug(3,100);drain(fill(0)){pour(fill(1),3);pour(0,empty(2));}echo(volume(3));','42'),
 ('jug(1,5);if_empty(fill(1)){echo("no");}else{echo(volume(1));} if_empty(empty(1)){echo("yes");}','5yes'),
 (jug('a"b\\c\nd\n'),'a"b\\c\nd\n')]
def register(reg):
    reg('jug','python',['-B','/tools/atlas03a/jug.py'],tests,'esolangs.org/w/index.php?title=Jug&oldid=36313')
