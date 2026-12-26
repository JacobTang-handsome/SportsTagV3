import struct,unittest
from decode import decode
def fixture():
 d=bytearray(struct.pack('<8IiII',0x45563501,1,2,2,0,0,3000,20,-3,115,0xef4017))
 for i in range(750):
  for k in (4,1,2,29):
   d.append((k<<3)|((i%4)<<1))
   d.extend(struct.pack('<IH',(i*96-3000)&0xffffffff,32) if k==4 else struct.pack('<3h',-1,2,30720 if k==29 else 0))
 return d
class Tests(unittest.TestCase):
 def test_valid_wrap(self):
  h,r=decode(fixture());self.assertEqual(h['near_320g_frames'],720)
  self.assertEqual(h['gyro_mean_dps'][0],-.14);self.assertAlmostEqual(h['hz_internal'],480*(1-.0039))
 def test_detect(self):
  for i in [16,20,44+28*80,44+28*80+2,44+28*80+7,44+28*80+21]:
   d=fixture();d[i]^=8
   with self.subTest(i=i),self.assertRaises(ValueError):decode(d)
if __name__=='__main__':unittest.main()
