import json, sys
# usage: python3 src/mk_design.py out.json NO 'name:orbit=metal,orbit=metal;...' ; groups: L2=deep orbits list via @L2
def build(NO, spec, groups):
    out=[]
    for item in spec.split(";"):
        item=item.strip()
        if not item: continue
        name, asg = item.split(":")
        o={str(i):"M0" for i in range(NO)}
        for a in asg.split(","):
            k,v=a.split("=")
            for kk in (groups[k] if k in groups else [k]): o[str(kk)]=v
        out.append({"name":name,"orbits":o})
    return {"designs":out}
if __name__=="__main__":
    fn, NO, spec = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    G={"DhL2":[2,3,6,7,10,13,19],"DhSUB":[1,5,9,12,15,16,18,23,25],"IhIN":[0,1,2,3,4,5,6],"IhDEEP":[0,1,2,3]}
    json.dump(build(NO, spec, G), open(fn,"w"))
