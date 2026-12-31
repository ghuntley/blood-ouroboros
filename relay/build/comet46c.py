import json
def prom(s):return '('+json.dumps(s,ensure_ascii=False)+')'
wrap={'promql':prom}
labels={'promql':['PromQL','Original PromQL constant-expression query engine / CPython WASI']}
controls=[('scalar(vector(6) * 7)','42'),('sum(clamp_max(vector(8), 6)) + 4','10'),('scalar(abs(vector(-7))) ^ 2','49'),('2 + 3 * 4','14'),(prom('A"\\b\nC'),'A"\\b\nC')]
negative='vector("oops")'
def register(reg):
 reg('promql','python',['-B','/tools/comet46c.py'],controls,'github.com/prometheus/prometheus')
