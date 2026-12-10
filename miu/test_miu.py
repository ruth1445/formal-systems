import itertools
import unittest
from miu import successors, explore, is_theorem, constructive_proof

class MIUTests(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(set(successors('MI')), {('MIU', 'I'), ('MII', 'II')})
        self.assertIn(('MUI', 'III'), set(successors('MIIII')))
        self.assertIn(('MIU', 'III'), set(successors('MIIII')))
        self.assertIn(('MI', 'IV'), set(successors('MIUU')))
    def test_invariant(self):
        search = explore(7, 80, 10000)
        self.assertTrue(all(is_theorem(w) for w in search.parents))
        self.assertIsNone(search.path('MU'))
    def test_constructive_proof(self):
        for n in range(9):
            for letters in itertools.product('IU', repeat=n):
                w = 'M' + ''.join(letters)
                proof = constructive_proof(w)
                self.assertEqual(proof is not None, is_theorem(w))
                if proof is not None:
                    current = 'MI'
                    for parent, rule, child in proof:
                        self.assertEqual(current, parent)
                        self.assertIn((child, rule), set(successors(parent)))
                        current = child
                    self.assertEqual(current, w)
    def test_bfs_path(self):
        s = explore(3)
        self.assertEqual(len(s.path('MUI')), 3)
        self.assertEqual(s.path('MI'), [])
        self.assertIsNone(s.path('MU'))

if __name__ == '__main__':
    unittest.main()
