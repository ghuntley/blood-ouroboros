import json
def emit(s):return 'emit | put body = '+json.dumps(s)+' | view stdout -field "body"\n'
wrap={'juttle':emit}
labels={'juttle':['juttle','Emit and put stream subset with local stdout view / CPython WASI']}
controls=[('emit -limit 3 | put i=count() | put a=i*2 | view stdout -field "a"','246'),('emit -points [{"x":4},{"x":6}] | put y=x+1 | view stdout -field "y"','57'),('emit | put x=6*7 | view stdout -field "x"','42'),(emit('h|"i\n'),'h|"i\n')]
def register(reg):reg('juttle','python',['-B','/tools/spire48601d.py'],controls,'github.com/juttle/juttle')
