def gsp(s):
 assert all(k not in s for k in ('${','<%','<g:','</g:'))
 return '<g:set var="code">'+s+'</g:set>${raw(code)}'
wrap={'groovygsp':gsp}
labels={'groovygsp':['Groovy Server Pages','Original Grails GSP tag and expression subset / WASI Python']}
def register(reg):
 reg('groovygsp','python',['-B','/tools/comet55b/run.py'],[
 ('<g:set var="n" value="${6*7}"/><g:if test="${n == 42}">${n}</g:if>','42'),
 ('<g:each in="${[2,4,6]}" var="i">${i+1},</g:each>','3,5,7,'),
 ('<g:set var="x"><b>&</b></g:set>${x}/${raw(x)}','&lt;b&gt;&amp;&lt;/b&gt;/<b>&</b>'),
 (gsp('abc\nxyz'),'abc\nxyz')],'grails.apache.org/docs/latest/guide/theWebLayer.html')
