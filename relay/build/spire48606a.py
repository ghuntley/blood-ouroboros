import json
def emit(s):return 'value = {text: '+json.dumps(s,ensure_ascii=False)+'}\nvalue.text\n'
wrap={'lazyevaldata':emit}
labels={'lazyevaldata':['Data','Independent lazy record calculus / QuickJS']}
def register(reg):
 reg('lazyevaldata','qjs',['--std','--script','/tools/spire48606a.js'],[
 ('a = {thing: "yay"}\na.thing','yay'),
 ('a = {b: next.name, c: missing}\nnext = {name: "selected"}\na.b','selected'),
 ('a = {key:"other", result:{choice:"no", other:"yes"}.(this.key)}\na.result','yes'),
 ('not={true:false false:true}\nnot.true','false'),
 ('true={val:true and:{true:{true:true false:false} false:{true:false false:false}}.(this.val)}\ntrue.and.true','true'),
 ('x={recursive:x, leaf:"done"}\nx.recursive.recursive.leaf','done')
 ],'esolangs.org/wiki/Data')
bad=[b'a={x:a.x} a.x',b'a={key:"val"} a.absent',b'a={x: } a.x']
