import unittest,struct,zlib
from client import decode
class Protocol(unittest.TestCase):
 def test_clip(self):
  a=[struct.pack('<H9h',i,*([-i]*9)) for i in range(720)]
  c=zlib.crc32(b''.join(a))
  self.assertEqual(decode(a,c)[719][1],-719)
  for bad in (a[:-1],a[::-1],a[:2]+a[1:]):
   self.assertRaises(ValueError,decode,bad,c)
  self.assertRaises(ValueError,decode,a,c^1)
if __name__=='__main__':unittest.main()
