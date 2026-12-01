import io, json, hashlib, tempfile, tarfile, unittest
from pathlib import Path
from heterotrain_explore import budget, parse_records, verify, compare

class TestExplore(unittest.TestCase):
    def test_budget(self):
        x=budget(8189195264,2,1543571456,40960,36,8,128)
        self.assertAlmostEqual(x['kv_cache_global_gib'],5.625)
        self.assertAlmostEqual(x['cpu_with_grad_gib']+2*x['gpu_per_rank_with_grad_gib'],x['global_with_grad_gib'])
        self.assertAlmostEqual(x['checkpoint_without_grad_gib'],76.26782357692719,places=4)
    def test_interleaved(self):
        e,bad=parse_records('{"event":"x","rank":0}{"event":"x","rank":1}\nnoise\n{broken')
        self.assertEqual((len(e),bad),(2,1))
    def test_compare(self): self.assertAlmostEqual(compare(216.85394798405468,113.24716718296986)['speedup'],1.9148730460841517)
    def test_verify(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.tar.gz'; raw=b'abc'; inv={'files':{'data.json':{'size':3,'sha256':hashlib.sha256(raw).hexdigest()}}}
            def create(data):
                with tarfile.open(p,'w:gz') as t:
                    for n,b in [('data.json',data),('FINAL_INVENTORY.json',json.dumps(inv).encode())]:
                        m=tarfile.TarInfo(n);m.size=len(b);t.addfile(m,io.BytesIO(b))
            create(raw);self.assertEqual(verify(p)['files_verified'],1)
            create(b'bad');self.assertRaises(ValueError,verify,p)
if __name__=='__main__': unittest.main()
