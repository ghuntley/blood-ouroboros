import json
def prog(s):return 'script; use std::logging::log; fn main() { '+s+' }\n'
def encode(s):return prog('log('+json.dumps(s)+');')
wrap={'sway19':encode}
labels={'sway19':['Sway','Fuel Sway script binding, u64 arithmetic and log receipt subset / CPython WASI']}
controls=[(prog('let mut n: u64 = 6; n = n * 7; log(n);'),'42'),(prog('let w = "yes"; log(w); log(9 % 2);'),'yes1'),(prog('let t = 14 / 3; log(t + 1);'),'5'),(encode('abc\n'),'abc\n')]
reject=prog('let z = 1; z = 2;')
def register(reg):reg('sway19','python',['-B','/tools/arc49719b/main.py'],controls,'github.com/FuelLabs/sway/blob/master/sway-lib-std/src/logging.sw')
