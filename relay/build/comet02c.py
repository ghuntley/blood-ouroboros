import json
def encode(s):return 'select '+json.dumps(s).replace('#{','\\u0023{')+' from in into out;\n'
wrap={'tremorquery':encode}
labels={'tremorquery':['tremor-query','Trickle stream projection and filtering / CPython WASI']}
def register(reg):
 reg('tremorquery','python',['-B','/tools/comet02c/trickle.py','{"x":6,"enabled":true}'],[
 ('select event.x * 7 from in into out;\n','42'),
 ('select "ignored" from in where event.x < 3 into out;\n',''),
 ('create stream mid;\nselect {"qty":event.x+1} from in where event.enabled into mid;\nselect event.qty * 2 from mid into out;\n','14'),
 ('select [event.x, event.enabled] from in into out;\n','[6,true]'),
 (encode('x#{q}→\n"\\'),'x#{q}→\n"\\')],'https://www.tremor.rs/docs/edge/language/reference/full/')
