head='^r3/lib/console.r3\n'
def encode(s):
    assert '\x00' not in s and '\r' not in s
    return head+': '+ ' .lf '.join('"'+v.replace('"','""')+'" .write' if v else '' for v in s.split('\n'))+' .flush ;\n'
wrap={'r3':encode}
labels={'r3':['r3','Independent r3 stack and console interpreter / CPython WASI']}
controls=[
 (head+'#side 8\n:square dup * ;\n: side square 1 + .emit .lf .flush ;\n','A\n'),
 (head+': 7 3 >? ( "yes" .write ) 6 <? ( "bad" .write ) drop .flush ;\n','yes'),
 (head+': 4 5 + 7 * 2 + .emit 32 .emit 32 33 + .emit .flush ;\n','A A'),
 (head+':hi "say ""Hi""" .write ;\n: 0 0? ( hi ) drop .flush ;\n','say "Hi"'),
 (encode('hi\n"there"\\world\n'),'hi\n"there"\\world\n')]
def register(reg):reg('r3','python',['-B','/tools/orbit23a/r3.py'],controls,'github.com/phreda4/r3/tree/047a08c8cd5ea74ef4dcb4701fbe162c53acac79')
