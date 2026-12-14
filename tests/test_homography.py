import unittest

import numpy as np

from task_02 import compute_Perspective, compute_error


class HomographyChecks(unittest.TestCase):
    def test_translation_reprojects_synthetic_points(self):
        source = np.array([[0, 0], [4, 0], [4, 3], [0, 3], [1, 1], [3, 2]], dtype=float)
        target = source + np.array([3.0, -2.0])
        homography = compute_Perspective(source, target)
        residuals, mean_error = compute_error(homography, source, target)
        np.testing.assert_allclose(residuals, 0, atol=1e-7)
        self.assertLess(float(mean_error), 1e-7)


if __name__ == "__main__":
    unittest.main()
