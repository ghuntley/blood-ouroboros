import json
def encode(s):
 return 'THROW '+json.dumps(s).replace(':',r'\u003a').replace(';',r'\u003b')+' TO OUT'
wrap={'throw58':encode}
labels={'throw58':['THROW THIS TO THAT','Assignment, reverse arithmetic updates, conditional dispatch, line jumps and output with JSON string notation / CPython WASI']}
controls=[('THROW 4 TO x\nTHROW x TO x - 2\nTHROW x TO OUT', '6'), ('THROW 3 TO x\nTHROW x TO x / 5\nTHROW x TO OUT', '15'), ('THROW 1 == 1 TO 3\nTHROW 4 TO OUT\nTHROW 8 TO OUT', '8'), ('THROW "Test" TO OUT', 'Test')]
negative='THROW unbound TO OUT'
def register(reg):reg('throw58',"python",["-B","/tools/arc49758a/main.py"],controls,'esolangs.org/w/index.php?title=THROW_THIS_TO_THAT&oldid=93433')
