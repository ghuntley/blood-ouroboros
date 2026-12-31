import subprocess as sp,sys,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]).resolve()
m=src/'node_modules'
old=Path(sys.argv[2]).resolve()/'node_modules'
out=base/'tools'
(src/'empty.cjs').write_text('module.exports={tmpDir:()=>"/"}')
f=m/'gorillascript/lib/utils.js'
f.write_text(f.read_text().replace('weakmap = WeakMap();','weakmap = new WeakMap();'))
f=m/'gorillascript/lib/jstranslator.js'
f.write_text(f.read_text().replace('= Map();','= new Map();'))
js={
'sml':(''+'@sosml/interpreter','let r=L.interpret(S,L.getFirstState());if(r.evaluationErrored||r.error)throw Error("SML failed");for(let w of r.warnings)if(w.type===-2)std.out.puts(w.message)'),
'aiscript':('./node_modules/@syuilo/aiscript/built/esm/index.js','new L.Interpreter({},{out:v=>std.out.puts(String(v.value))}).execSync(L.Parser.parse(S))'),
'imba':('imba/imbac.js','(0,eval)(L.compile(S).js)'),
'nadesiko':('./node_modules/nadesiko3/core/src/nako3.mjs','let c=new L.NakoCompiler();c.logger.addListener("stdout",e=>std.out.puts(e.noColor));c.run(S)'),
'gorilla':('gorillascript/lib/gorilla.js','L.withPrelude('+(src/'tmp/gs-jsprelude-0.9.10.cache').read_text()+');(0,eval)(L.compileSync(S).code)'),
}
banner='globalThis.TextEncoder=class {};globalThis.TextDecoder=class {};globalThis.global=globalThis;globalThis.window=globalThis;globalThis.self=globalThis;globalThis.process={env:{},cwd:()=>"/"};globalThis.setTimeout=(f)=>f();globalThis.console={log:print,warn(){},error(){}};'
def build(n,entry):
 p=sp.run([str(m/'@esbuild/darwin-arm64/bin/esbuild'),'--bundle','--platform=browser','--minify-whitespace','--legal-comments=inline','--log-level=error','--alias:source-map='+str(old/'source-map/source-map.js'),'--alias:assert=./node_modules/assert/build/assert.js','--alias:util=./node_modules/util/util.js','--alias:fs=./empty.cjs','--alias:os=./empty.cjs','--alias:path=path-browserify','--banner:js='+banner,'--outfile='+str(out/(n+'.js'))]+['--external:'+mod for mod in 'tty readline module vm crypto child_process url stream constants uglify-js system repl file http https node:*'.split()],cwd=src,input=entry.encode(),capture_output=True)
 if p.returncode: print(n,p.stderr[:155])
for n,(lib,body) in js.items():
 build(n,'const L=require("'+lib+'"),S=std.in.readAsString();'+body)
(out/'sibilant.js').write_text(banner+'\n'+(m/'sibilant/lib/browser.js').read_text()+'\n;(0,eval)(sibilant.sibilize(std.in.readAsString()));')
r=old/'rapydscript-ng/release'
(out/'rapyd.js').write_text(banner+'var exports={};\n'+(r/'compiler.js').read_text()+"""
;(async()=>{let ast=await exports.parse(std.in.readAsString(),{_src_hash:"stdin"});let o=new exports.OutputStream({baselib_plain:"""+json.dumps((r/'baselib-plain-pretty.js').read_text())+""",beautify:true,js_version:6,private_scope:false});ast.print(o);(0,eval)(o.get())})().catch(e=>{std.err.puts(String(e)+e.stack);std.exit(1)})""")
