def encode(s):
 assert s.isascii()
 return '"'+s.translate({10:'\\n',34:'\\"',92:'\\\\',91:'\\[',123:'\\{'})+'"\n'
wrap={'naplang':encode}
labels={'naplang':['Not A Programming Language','NAP queue, counter, branch and interpolation subset / CPython WASI']}
def register(reg):
 reg('naplang','python',['-B','/tools/pulse31a/nap.py'],[
 ('e 6; e 7; d X; d Y; "[X*Y]"','42'),
 ('c I 3 1 {"[I]"}','321'),
 ('e 1; d V; w (l V 8) {"[V]"; a V V}','124'),
 ('i (n (e 4 5)) {"ok"};x {"no"}','ok'),
 (encode('x"y\\[hi]{a}\n'),'x"y\\[hi]{a}\n')],
 'esolangs.org/wiki/Not_A_Programming_Language')
