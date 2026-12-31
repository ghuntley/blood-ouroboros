import json
def kernel(body,workers=1):
 attr='__attribute__((reqd_work_group_size(%d,1,1)))\n'%workers if workers!=1 else ''
 return attr+'__kernel void work(void) {\n'+body+'\n}\n'
def emit(s):
 assert s.isascii()
 return kernel('printf("%s", '+json.dumps(s)+');')
wrap={'opencl':emit}
labels={'opencl':['OpenCL','Independent OpenCL C integer kernel interpreter / QuickJS']}
def register(reg):
 reg('opencl','qjs',['--std','--script','/tools/pulse06d.js'],[
 (kernel('int2 v = (int2)(6,7); printf("%d", v.x * v.y);'),'42'),
 (kernel('int i = (int)get_global_id(0); printf("%d", i*i);',4),'0149'),
 (kernel('int2 v = (int2)(1,3); int2 z = v * 3 + (int2)(2,4); printf("%d %d", z.y, z.x);'),'13 5'),
 (kernel('int i = (int)get_local_id(0); if (i == 2) { printf("n=%d", (int)get_global_size(0)); }',5),'n=5'),
 (kernel('int total=0; for(int i=1; i<=6; i++){total += i;} printf("%d",total);'),'21'),
 (emit('a"b\\c\t\n%done'),'a"b\\c\t\n%done')
 ],'registry.khronos.org/OpenCL/specs/3.0-unified/html/OpenCL_C.html')
bad=[kernel(s).encode() for s in ('printf("%d",missing);','int2 v = (int2)(1,2,3);','int n = 7/0;')]
