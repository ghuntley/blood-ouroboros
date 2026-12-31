import json
def query(s):
    return 'let $s := '+json.dumps(s)+' return $s\n'
wrap={'jsoniq':query}
labels={'jsoniq':['JSONiq','JSONiq arrays, FLWOR and string functions subset / CPython WASI']}
controls=[
('let $a := ["ab","cd","ef"] return string-join(for $x in $a[] return upper-case($x), "-")','AB-CD-EF'),
('string-join(for $x in ["hello","abc"][] return substring($x,2,2),"")','elbc'),
('let $x := "Ab" return concat(lower-case($x),upper-case($x))','abAB'),
(query('A"\nB\\'),'A"\nB\\')]
def register(reg):
    reg('jsoniq','python',['-B','/tools/atlas43b/query.py'],controls,'www.jsoniq.org/docs/Introduction_to_JSONiq/html/index.html')
