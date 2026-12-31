import json
def encode(s):
    assert s.isascii()
    return 'new(data)\nlit(data, '+json.dumps(s)+')\nnew(out)\nlit(out, "Stdout")\nptr(out, data)\ndel(Main)\n'
wrap={'layercake':encode}
labels={'layercake':['LayerCake','LayerCake named stacks and evaluation / CPython WASI']}
controls=[
 ('new(numbers)\nlit(numbers, 6)\nlit(numbers, 7)\nmul(numbers)\nnew(out)\nlit(out,"Stdout")\nptr(out,numbers)\ndel(Main)\n','42'),
 ('new(code)\nlit(code, "add(nums)")\nlit(code,"ptr(out, nums)")\nnew(nums)\nlit(nums, 3)\nlit(nums, 4)\nnew(out)\nlit(out, "Stdout")\neval(code)\nlit(out,"Stdout")\nlit(nums, 7)\neval(code)\ndel(Main)\n','714'),
 ('new(gate)\nlit(gate,1)\nnew(stop)\nlit(stop,"del(Main)")\nzeval(stop,gate)\nlit(Stdout,"yes")\nlit(gate,0)\nzeval(stop,gate)\nlit(Stdout,"no")\n','yes'),
 (encode('a "\\$x \t\n'),'a "\\$x \t\n')]
def register(reg):
    reg('layercake','python',['-B','/tools/orbit05b/cake.py'],controls,'esolangs.org/w/index.php?title=LayerCake&oldid=190965')
