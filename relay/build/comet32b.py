"""Four Stacks OS flush."""
def encode(s):
 assert s.isascii() and s
 marker='__INSERT_TABLE__'
 esc={i:('\\x%02x'%i) for i in range(128) if not chr(i).isalnum()}
 return '+'+marker.join(t.translate(esc) for t in s.split(marker))+'-.'
wrap={'fourstacks':encode}
labels={'fourstacks':['4s (Four Stacks)','Four stacks typed interpreter / Python WASI']}
controls=[
 ("+'6'+'7'{*}*-.","42"),
 ("+'3':[+hi-.)]","hihihi"),
 ("+hello>+world-<-.","helloworld"),
 ("+a-+b-$+z-.","za"),
 ("+\"3.75\"/+'3'?-.",'1'),
 ("+'0':[+ignore-.)]+yes-.","yes"),
 (encode('ab+c!\n"ok"'),'ab+c!\n"ok"')]
bad=['^',"+'bad'","+'2':[","!bad","+'1'+'0'{/}"]
def register(reg):reg('fourstacks','python',['-B','/tools/comet32b/four.py'],controls,'esolangs.org/w/index.php?title=4s_(Four_Stacks)&oldid=180732')
