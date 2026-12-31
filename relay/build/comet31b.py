import json
def wrap_record(s):return 'D '+json.dumps(s)+'\n'
wrap={'recordlang':wrap_record}
labels={'recordlang':['Record','Regex concatenate read display / CPython WASI']}
def register(reg):
 reg('recordlang','python',['-B','/tools/comet31b/record.py'],[
 ('CO x "abc"\nCO x x\nD x','abcabc'),
 ('RE 5 "([a-z]+)([0-9]+)" "abi36" a b\nD b\nD a','36abi'),
 ('D y\nRE 4 "[A-Z]" "4"\nD "bad"\nD "nice"','nice'),
 ('CO x "A"\nCO x x\nRE 2 "AAAA" x\nD x','AAAA'),
 (wrap_record('a"\\\n\tQ'),'a"\\\n\tQ')],
 'esolangs.org/wiki/Record')
