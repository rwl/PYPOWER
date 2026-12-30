"""Regression tests for fractional generator outputs in runpf."""

from os.path import dirname, join
from unittest import TestCase

from numpy import pad
from numpy.testing import assert_allclose
from scipy.io import loadmat

from pypower.case9 import case9
from pypower.case9Q import case9Q
from pypower.ext2int import ext2int
from pypower.idx_bus import PD
from pypower.idx_gen import PG, QG
from pypower.ppoption import ppoption
from pypower.runpf import runpf


class TestGeneratorPrecision(TestCase):
    def test_ac_generation(self):
        reference = loadmat(join(dirname(__file__), 'soln9_pf.mat'))
        for case in (case9, case9Q):
            with self.subTest(case=case.__name__):
                result, success = runpf(case(), ppoption(VERBOSE=0, OUT_ALL=0))
                self.assertTrue(success)
                assert_allclose(result['gen'][:, [PG, QG]],
                                reference['gen_soln'][:, [PG, QG]], atol=1e-6)

    def test_dc_internal_integer_generation(self):
        case = case9()
        case['gen'] = case['gen'].astype(int)
        case['bus'][4, PD] += 0.5
        # Reserve branch flow columns before saving the external layout.
        case['branch'] = pad(case['branch'], ((0, 0), (0, 4)))
        internal = ext2int(case)
        options = ppoption(VERBOSE=0, OUT_ALL=0, PF_DC=True)
        result, success = runpf(internal, options)
        self.assertTrue(success)
        self.assertAlmostEqual(result['gen'][:, PG].sum(),
                               case['bus'][:, PD].sum())
