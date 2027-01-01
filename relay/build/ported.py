def wat(s):
 data=''.join(c if ' '<=c<='~' and c not in '"\\' else '\\%02x'%ord(c) for c in s)
 return f'''(module
(import "wasi_snapshot_preview1" "fd_write" (func $out (param i32 i32 i32 i32) (result i32)))
(memory (export "memory") {max(64, (len(s) + 65600) // 65536)})
(data (i32.const 16) "'''+data+'''")
(func (export "_start") (local $p i32) (local $n i32)
(local.set $p (i32.const 16))
(loop $l (local.set $p (i32.add (local.get $p) (i32.const 1)))
(br_if $l (i32.load8_u (local.get $p))))
(i32.store (i32.const 0) (i32.const 16))
(i32.store (i32.const 4) (i32.sub (local.get $p) (i32.const 16)))
(loop $write
(if (call $out (i32.const 1) (i32.const 0) (i32.const 1) (i32.const 8)) (then unreachable))
(local.set $n (i32.load (i32.const 8)))
(if (i32.eqz (local.get $n)) (then unreachable))
(i32.store (i32.const 0) (i32.add (i32.load (i32.const 0)) (local.get $n)))
(i32.store (i32.const 4) (i32.sub (i32.load (i32.const 4)) (local.get $n)))
(br_if $write (i32.load (i32.const 4))))))'''
def bc(s):
 if '"' in s:return 'print "'+s.replace(chr(92),chr(92)*2).replace('"','",asciify(34),"')+'"\n'
 return '"'+s+'"\n'
wrap={
 'moon':lambda s:'io.write [====['+s+']====]',
 'teal':lambda s:'local s: string = '+__import__('json').dumps(s)+';io.write(s)',
 'bc':bc,
 'wat':lambda s:wat(s).replace('\n',' ')
}
labels={'teal':['Teal','tl.gen'],'moon':['MoonScript','MoonScript with Lua parser'],'bc':['bc','Gavin Howard bc'],'wat':['WebAssembly text','wat + Wasmer']}
def register(reg):
 reg('wat','wat',[],[(wat('ok'),'ok'),(wat('A').replace('(local.set $p (i32.const 16))','(i32.store8 (i32.const 16) (i32.mul (i32.const 7) (i32.const 10))) (local.set $p (i32.const 16))'),'F')],'webassembly.github.io/spec/core/text/')
 reg('bc','bc',['-qP'],[('6*7\n','42\n'),('for (i=0;i<3;i++) print i\n','012')],'github.com/gavinhoward/bc')
 reg('teal','lua',['/tools/teal.lua'],[('local x: integer = 7;print(x*6)','42\n'),('local xs: {number} = {1,2,3};print(#xs)','3\n')],'teal-language.org/')
 reg('moon','lua',['/tools/moon.lua'],[('cube = (n) -> n^3\nprint cube 2','8.0\n'),('print table.concat [x for x=1,3]','123\n')],'moonscript.org/')
