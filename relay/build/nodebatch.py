from pathlib import Path
import sys,subprocess as sp
root=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]).resolve()
m=src/'node_modules'
(src/'empty.cjs').write_text('module.exports={}') 
(m/'roy/src/embed.js').write_text((m/'roy/src/compile.js').read_text().split('if(exports && !module.parent)')[0])
js={
'jsone':('json-e','L(JSON.parse(S),{})'),
'xslt':('xslt-processor','new L.Xslt().xsltProcess(new L.XmlParser().xmlParse("<root/>"),new L.XmlParser().xmlParse(S))'),
'apl':('apl','L(S).toString()'),
'commonlisp':('jscl','L.evaluateString(S)'),
'wisp':('wisp/compiler.js','L.evaluate(S)'),
'pogo':('pogo/lib/parser/compiler.js','L.evaluate(S)'),
'roy':('roy/src/embed.js','(0,eval)(L.compile(S,{}, {nodejs:true}).output)'),
'coco':('coco','L.run(S)'),
'algebrite':('algebrite','(x=>x.str===""?x.toString():x.str)(L.eval(S))'),
'jexl':('jexl','L.evalSync(S)'),
'expreval':('expr-eval','L.Parser.evaluate(S)'),
'formula':('@adobe/json-formula','L.jsonFormula({}, {}, S)'),
'filtrex':('filtrex','L.compileExpression(S)({})'),
'twig':('twig','L.twig({data:S}).render({})'),
'ejs':('./node_modules/ejs/ejs.js','L.render(S,{})'),
'dust':('dustjs-linkedin/dist/dust-full.js','L.renderSource(S,{},(e,r)=>{if(e)throw e;std.out.puts(r)})'),
'pug':('pug','L.render(S,{})')
}
for n in sys.argv[2:] or js:
 lib,expr=js[n]
 if n=='commonlisp':
  from jscl_patch import optimize
  d=root/'build/jscl'
  sp.run(['node',str(d/'bundle.cjs')],cwd=src,check=True)
  (root/'tools/commonlisp.js').write_bytes(optimize((d/'original.js').read_bytes()))
  continue
 if n in ('pogo','dust'):
  file = 'pogo/pogo.js' if n=='pogo' else lib
  (root/'tools'/(n+'.js')).write_text('var window=globalThis;var self=window;\n'+(m/file).read_text()+'\n;var L=window.'+('pogoscript' if n=='pogo' else n)+', S=std.in.readAsString();var r='+expr+';if(r!==undefined)std.out.puts(String(r));')
  continue
 entry=('globalThis.Buffer=require("buffer").Buffer;' if n=='wisp' else '')+'const L=require("'+lib+'"), S=std.in.readAsString();const r='+expr+';if(r instanceof Error)throw r;if(r instanceof Promise)r.then(x=>std.out.puts(String(x))).catch(e=>{std.err.puts(String(e));std.exit(1)});else if(r!==undefined)std.out.puts(String(r));'
 banner='globalThis.phantom={};globalThis.console={log(){},warn(){},error(){}};globalThis.Intl=globalThis.Intl||{};globalThis.window={addEventListener(){}};globalThis.self=globalThis;globalThis.global=globalThis;globalThis.process={version:"v18.0.0",versions:{node:"18.0.0"},env:{},argv:[],cwd(){return "/"},nextTick:f=>f()};globalThis.setTimeout=(f)=>f();'
 p=sp.run([str(m/'@esbuild/darwin-arm64/bin/esbuild'),'--bundle','--platform=browser','--minify-whitespace','--legal-comments=inline','--log-level=error','--alias:source-map=./node_modules/source-map/source-map.js','--alias:assert=./node_modules/assert/build/assert.js','--alias:util=./node_modules/util/util.js','--alias:os=./empty.cjs','--alias:fs=./empty.cjs','--alias:path=path-browserify','--banner:js='+banner,'--outfile='+str(root/'tools'/(n+'.js'))]+['--external:'+mod for mod in 'fs tty readline module vm crypto util os child_process assert url stream events constants uglify-js system repl file http https node:*'.split()],cwd=src,input=entry.encode(),capture_output=True)
 if p.returncode: print(n,p.stderr[:160])
