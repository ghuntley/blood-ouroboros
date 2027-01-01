from teamrustp import Generated, encoders
from functools import lru_cache
seed='SEED '
double='DIGEST EXCRETE '
reset='DIGEST PRONOUNCE DIGEST EXCRETE '+'CONSUME '*8+'EXCRETE '
@lru_cache(None)
def emit(c):
 return double.join(seed if b=='1' else '' for b in f'{ord(c):07b}')+reset
def wat(item):
 data=''.join(c if ' '<=c<='~' and c not in [chr(34),chr(39),chr(92),chr(96)] else chr(92)+'%02x'%ord(c) for c in item.target)
 code=f'''(module
(import "wasi_snapshot_preview1" "fd_write" (func $out (param i32 i32 i32 i32)(result i32)))
(memory (export "memory") {max(512, (65536 + len(item.target) + 1 + 65535) // 65536)})
(data (i32.const 32) "'''+seed+double+reset+'''")
(data (i32.const 65536) "'''+data+'''")
(global $q (mut i32) (i32.const 1024))
(func $a (param i32 i32)
 global.get $q local.get 0 local.get 1 memory.copy
 global.get $q local.get 1 i32.add global.set $q)
(func $f (local i32)
 i32.const 1024 local.set 0
 loop
 i32.const 0 local.get 0 i32.store
 i32.const 4 global.get $q local.get 0 i32.sub i32.store
 i32.const 1 i32.const 0 i32.const 1 i32.const 8 call $out if unreachable end
 local.get 0 i32.const 8 i32.load i32.add local.tee 0 global.get $q i32.lt_u br_if 0
 end i32.const 1024 global.set $q)
(func (export "_start") (local i32 i32 i32)
 i32.const 65536 local.set 0
 loop
 local.get 0 i32.load8_u local.set 1
 i32.const 64 local.set 2
 loop
 local.get 1 local.get 2 i32.and if i32.const 32 i32.const 5 call $a end
 local.get 2 i32.const 1 i32.shr_u local.tee 2 if
 i32.const 37 i32.const 15 call $a br 1 end
 end
 i32.const 52 i32.const '''+str(len(reset))+''' call $a
 global.get $q i32.const 65000 i32.gt_u if call $f end
 local.get 0 i32.const 1 i32.add local.tee 0 i32.load8_u br_if 0
 end global.get $q i32.const 1024 i32.gt_u if call $f end))'''
 return ' '.join(line.strip() for line in code.splitlines())
wrap={'slow_acv_mammalian':lambda s:Generated(s,emit),'wat':wat}
encoders['slow_acv_mammalian']=emit
labels={'slow_acv_mammalian':['SLOW ACV MAMMALIAN','Ouroboros Rust']}
def register(reg):
 reg('slow_acv_mammalian','teamrustar',['slow_acv_mammalian'],[(emit('A'),'A'),('SEED '*5+'FISSION DIGEST PRONOUNCE',chr(4))],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/slow_acv_mammalian')
