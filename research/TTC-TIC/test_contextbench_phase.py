import unittest
from contextbench_phase import Cycle,phase_distance,robust_window,stage,acquire
class Phase(unittest.TestCase):
    def setUp(self):self.c=Cycle("fixture",4,1,"v1")
    def test_quotient(self):
        self.assertEqual(self.c.observe(1)["phase"],self.c.observe(5)["phase"])
        self.assertNotEqual(self.c.observe(1)["cycle_number"],self.c.observe(5)["cycle_number"])
    def test_negative_tick(self):self.assertEqual(self.c.observe(0)["phase"],3)
    def test_distance(self):self.assertEqual(phase_distance(self.c,0,3),1)
    def test_window(self):
        for p,e in [([1,2],"PASS"),([0],"FAIL"),([0,1],"Unknown"),([],"Infeasible")]:
            self.assertEqual(robust_window(self.c,p,[1,2]),e)
    def test_acyclic(self):self.assertEqual(stage("select",["search","select","verify"])["phase"]["status"],"NA")
    def test_acquire(self):
        w={"a":[0],"b":[1],"c":[0,1]}
        self.assertEqual(acquire(w,self.c,w,1),["a","c"])
        self.assertEqual(acquire(w,self.c,w,2),["b","c"])
    def test_invalid(self):
        with self.assertRaises(ValueError):Cycle("x",0,0,"v1")
        with self.assertRaises(ValueError):robust_window(self.c,[4],[0])
    def test_rotation(self):
        for a in range(4):
            for b in range(4):
                self.assertEqual(phase_distance(self.c,a,b),phase_distance(self.c,(a+1)%4,(b+1)%4))
