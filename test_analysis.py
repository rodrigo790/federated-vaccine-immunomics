import unittest, numpy as np
from analysis import aggregate


class FedTest(unittest.TestCase):
    def test_weighted_update(self):
        np.testing.assert_allclose(aggregate([[1.0, 3.0], [5.0, 7.0]], [1, 3]), [4, 6])
