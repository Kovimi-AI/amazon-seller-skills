import json,random,subprocess,sys,unittest,tempfile,csv,io
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D
from copy import deepcopy
import jsonschema,openpyxl

TESTS=Path(__file__).resolve().parent
SKILL=TESTS.parent/"skills"/"amazon-profit-analyzer"
base=json.loads((SKILL/"assets/base.json").read_text())
def call(*args,stdin=None,code=0,bare=False):
    cmd=[sys.executable]+(["-S"] if bare else [])+[str(SKILL/"scripts/main.py"),*map(str,args)]
    p=subprocess.run(cmd,input=stdin,capture_output=True)
    data=json.loads(p.stdout)
    if p.returncode!=code:
        raise AssertionError((args,p.returncode,data.get("error",data.get("issues"))))
    return data

def calc(item,task="analyze",cur="USD",code=0,**kw):
    req=dict(schema_version="1.0",task=task,currency=cur,item=item,**kw)
    r=call("run","--stdin",stdin=json.dumps(req).encode(),code=code)
    return r["error"]["code"] if code else r["items"][0]

def fixed(c="16.50",a="3",p="30",r="0.15",**extra):
    return dict(fixed_total=c,ad_mode="fixed",ad_value=a,price=p,referral_rate=r,**extra)

def load_schema(k):
    return json.loads((SKILL/"references"/"schemas"/(k+".schema.json")).read_text())

class Golden(unittest.TestCase):
    def setUp(self):
        self.b=deepcopy(base)
        self.x=self.b["item"]
    def example(self):
        return calc(self.x,"scenario",scenarios=self.b["scenarios"])
    def test_G01(self):
        i=self.example()
        self.assertEqual(i["display_values"]["referral_fee"],"$4.50")
        self.assertEqual([i["display_values"][k] for k in ("unit_profit","margin","roi","contribution")],["$6.00","20.00%","36.36%","$600.00"])
        self.assertEqual(i["metrics"]["break_even"]["minimum_price"],"22.95")
        self.x.update(freight="1.50",other="1")
        self.assertEqual(D(calc(self.x)["metrics"]["unit_profit"]),6)
        self.x.update(price="22.94")
        self.assertEqual(D(calc(self.x)["metrics"]["unit_profit"]),D("-.001"))
    def test_G02(self):
        x=dict(fixed_total="18",ad_mode="included",referral_rate="0.15",target_margin="0.25")
        for y in (x,x|{"price":"30"}):
            i=calc(y,"price")
            self.assertIsNone(i["metrics"]["roi"])
            self.assertIn("ROI_BASIS_UNKNOWN",i["reasons"])
            self.assertEqual(i["metrics"]["target_margin_price"]["minimum_price"],"30.00")
            self.assertEqual(i["metrics"]["break_even"]["minimum_price"],"21.18")
    def test_G03(self):
        for profit,expected in [("8","32.50"),("9","33.53")]:
            self.x["target_profit"]=profit
            m=calc(self.x)["metrics"]
            self.assertEqual(m["target_margin_price"]["minimum_price"],"32.50")
            self.assertEqual(m["target_profit_price"]["minimum_price"],"32.36" if profit=="8" else expected)
            self.assertEqual(m["joint_minimum_price"],expected)
    def test_G04(self):
        self.x.update(price="29.99",product="6.50",freight="2.30",fulfillment="5.20",other="0",ad_mode="rate",ad_value="0.20")
        i=calc(self.x)
        self.assertEqual(D(i["metrics"]["unit_profit"]),D("5.4935"))
        self.assertEqual([i["display_values"][k] for k in ("unit_profit","margin","roi")],["$5.49","18.32%","39.24%"])
        self.assertEqual(i["metrics"]["break_even"]["minimum_price"],"21.54")
        self.assertEqual(i["metrics"]["target_margin_price"]["minimum_price"],"35.00")
        self.x["price"]="30"
        self.assertEqual(D(calc(self.x)["metrics"]["unit_profit"]),D("5.5"))
    def test_G05(self):
        t=self.example()["scenarios"][0]
        self.assertEqual(t["display_values"]["unit_profit"],"$1.91")
        self.assertEqual(t["display_values"]["margin"],"7.07%")
        self.assertEqual(D(t["unit_delta"]),D("-4.09"))
        self.assertEqual(t["metrics"]["break_even"]["minimum_price"],"24.70")
        self.b["scenarios"][0]["overrides"]["ad_value"]="5"
        self.assertEqual(self.example()["scenarios"][0]["display_values"]["unit_profit"],"$0.91")
    def test_G06(self):
        t=self.example()["scenarios"][1]
        self.assertEqual(t["display_values"]["cost_total"],"$17.50")
        self.assertEqual(t["display_values"]["unit_profit"],"-$1.25")
        self.assertEqual(t["display_values"]["margin"],"-5.00%")
        self.assertEqual(t["metrics"]["break_even"]["minimum_price"],"26.48")
        self.b["scenarios"][1]["overrides"].pop("freight")
        self.assertEqual(self.example()["scenarios"][1]["display_values"]["unit_profit"],"-$0.25")
    def test_G08(self):
        for a in ("1","2"):
            m=calc(fixed("0",a,"10","0.1"))["metrics"]
            self.assertIsNone(m["roi"])
            self.assertEqual(D(m["unit_profit"]),9-int(a))
            self.assertEqual(D(m["margin"]),D(9-int(a))/10)
    def test_G09(self):
        m=calc(fixed("10","0",target_margin="0.85"))["metrics"]
        self.assertIsNone(m["target_margin_price"]["minimum_price"])
        self.assertEqual(m["break_even"]["minimum_price"],"11.77")
        for cost,rate,want in [("10","0.9",None),("0","0.85","0.01"),("0","0.86",None)]:
            x=fixed(cost,rate)
            x["ad_mode"]="rate"
            self.assertEqual(calc(x)["metrics"]["break_even"]["minimum_price"],want)
    def test_G10(self):
        m=calc(fixed("1000","0","1176"),cur="JPY")["metrics"]
        self.assertEqual(m["break_even"]["minimum_price"],"1177")
        self.assertEqual(D(m["unit_profit"]),D("-0.4"))
        self.assertEqual(calc(fixed("1000","0"),cur="CHF",price_step="0.05")["metrics"]["break_even"]["minimum_price"],"1176.50")
    def test_G11(self):
        for x in (fixed(product="0"),fixed()|{"ad_mode":"included"}):
            self.assertEqual(calc(x,code=2),"DOUBLE_COUNT")
    def test_G12(self):
        x=fixed()
        x.pop("ad_mode")
        self.assertEqual(calc(x,code=3),"AD_BASIS_UNKNOWN")
        for share in ("0.4","0.5"):
            x.update(ad_mode="rate",ad_value=str(D("0.2")*D(share)))
            i=calc(x,assumptions=["Confirmed ACOS 0.2 times attributed share "+share])
            self.assertEqual(D(i["fee_breakdown"]["ad_cost"]),6*D(share))
            self.assertIn(share,i["assumptions"][0])
    def test_G13(self):
        for mode,v,u,display in [("fixed","3","4.725","$4.73"),("rate","0.1","4.875","$4.88")]:
            self.x.update(ad_mode=mode,ad_value=v)
            tests=calc(self.x,sensitivity=True)["sensitivity"]
            t=next(z for z in tests if z["name"]=="price-5%")
            self.assertEqual(D(t["metrics"]["unit_profit"]),D(u))
            self.assertEqual(t["display_values"]["unit_profit"],display)
            self.assertEqual(t["display_values"]["break_even"]["minimum_price"],"$22.95" if mode=="fixed" else "$22.00")
    def test_G14(self):
        for v in ("0.40","1.40"):
            self.x.update(storage=v,return_loss="0.60")
            i=calc(self.x)
            self.assertEqual(i["display_values"]["roi"],"28.57%" if v=="0.40" else "21.62%")
            self.assertEqual(D(i["metrics"]["unit_profit"]),D("5.4")-D(v))
    def test_contracts(self):
        for k,v in dict(request=self.b,result=call("run","--stdin",stdin=json.dumps(self.b).encode()),
               mapping=dict(source_hash="0"*64,sheet="CSV",columns={"SKU":"sku"},confirmed=True)).items():
            schema=load_schema(k)
            jsonschema.validate(v,schema)
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(json.loads((TESTS/"fixtures"/("invalid-"+k+".json")).read_text()),schema)
    def test_invalid(self):
        for value in [True,1,"NaN","-1","Infinity",None,"15%"]:
            calc(fixed(c=value),code=2)
        for raw in [b'{"item":{},"item":{}}',b'{"price":NaN}']:
            call("run","--stdin",stdin=raw,code=2)
        for change in [{"currency":"EUR"},{"scenarios":[]},{"ad_mode":"rate"},{"product":"3"}]:
            calc(fixed(),"scenario",scenarios=[dict(name="test",overrides=change)],code=3 if "ad_mode" in change else 2)
    def test_properties_seed_1225(self):
        rng=random.Random(1225)
        for n in range(120):
            cost=rng.randrange(0,5000)
            price=rng.randrange(1,20000)
            rate=rng.randrange(0,100)
            ads=rng.randrange(0,100)
            target=rng.randrange(0,100)
            step=rng.choice([1,5,100])
            s=lambda v:str(D(v)/100)
            item=fixed(s(cost),s(ads),s(price),s(rate),units=n,target_profit="1",target_margin=s(target))
            item["ad_mode"]="rate"
            with self.subTest(seed=1225,n=n,item=item,step=step):
                t=calc(item,"scenario",price_step=s(step),scenarios=[
                    dict(name="cost",overrides={"fixed_total":s(cost+100)}),
                    dict(name="price",overrides={"price":s(price+100)}),
                    dict(name="units",overrides={"units":n*2})])
                a,b,c=t["scenarios"]
                k=F(100-rate-ads,100)
                self.assertEqual(F(a["unit_delta"]),-1)
                self.assertEqual(F(b["unit_delta"]),k)
                self.assertEqual(F(c["unit_delta"]),0)
                self.assertEqual(F(c["metrics"]["contribution"]),2*F(t["metrics"]["contribution"]))
                for key,d,rhs in [("break_even",k,cost),("target_profit_price",k,cost+100),("target_margin_price",k-F(target,100),cost)]:
                    q=t["metrics"][key]["minimum_price"]
                    if d<0 or d==0 and rhs:
                        self.assertIsNone(q)
                    else:
                        cents=F(q)*100
                        self.assertTrue(cents%step==0 and cents*d>=rhs and (cents==step or (cents-step)*d<rhs))
    def test_tiny(self):
        t=calc(fixed("0.000000000001","0","0.000000000001"))
        self.assertEqual(t["display_values"]["unit_profit"],"-$0.00")
        self.assertEqual(t["metrics"]["performance"],"LOSS")
