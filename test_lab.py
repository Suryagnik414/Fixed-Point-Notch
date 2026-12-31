import unittest

import numpy as np

import lab


class TestLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = lab.tempfile.TemporaryDirectory()
        cls.tick = staticmethod(lab.build(cls.folder.name))

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_exact(self):
        k = np.rint(lab.coefficients(0.96) * 16384).astype(int).tolist()
        x = np.random.default_rng(11).integers(-32768, 32768, 2048).tolist()
        out = [0, 0]
        hist = [0, 0]
        for v in x:
            a = sum(
                i * j for i, j in zip(k, [v, hist[-1], hist[-2], -out[-1], -out[-2]])
            )
            y = ((abs(a) + 8192) // 16384) * (1 if a >= 0 else -1)
            out.append(max(-32768, min(32767, y)))
            hist.append(v)
        np.testing.assert_equal(lab.filter_c(self.tick, k, x), out[2:])

    def test_saturation(self):
        np.testing.assert_equal(
            lab.filter_c(self.tick, [32000, 0, 0, 0, 0], [30000, -30000]),
            [32767, -32768],
        )

    def test_poles(self):
        k = np.rint(lab.coefficients(0.96) * 16384) / 16384
        self.assertTrue(np.all(abs(np.roots([1, *k[3:]])) < 1))


if __name__ == "__main__":
    unittest.main()
