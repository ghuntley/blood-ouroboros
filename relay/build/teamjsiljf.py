def kaiview(s):
 return "export default function Relay(props){return <>{'"+s.replace("\\","\\\\").replace("'","\\'")+"'}</>;}\n"
wrap={'kaiview':kaiview}
labels={'kaiview':['Kai','@handylib/kai-engine 0.1.5 / QuickJS']}
def register(reg):
 reg('kaiview','qjs',['--std','--script','/tools/teamjsiljf-kaiview.js'],[('export default function Multiply(props){return <>{6*7}</>;}','42'),('export default function List(props){const a = [3,4]; return <>{a.map(x => x+1)}</>;}','45')],'www.npmjs.com/package/@handylib/kai-engine/v/0.1.5')
