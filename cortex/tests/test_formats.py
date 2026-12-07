import os
import tempfile

import numpy as np

import cortex
from cortex.formats import read_gii, write_gii

from numpy.testing import assert_array_equal

def test_write_read_gii():
    wm, polys = cortex.db.get_surf("S1", "wm", "lh")
    # make sure they are int32 or nibabel will complain
    wm = wm.astype(np.int32)
    polys = wm.astype(np.int32)
    with tempfile.TemporaryDirectory() as tmpdir:
        fnout = os.path.join(tmpdir, "out.gii")
        write_gii(fnout, wm, polys)
        wm2, polys2 = read_gii(fnout)
        assert_array_equal(wm, wm2)
        assert_array_equal(polys, polys2)



def test_write_gii_casts_polys():
    # get_surf returns uint32 polys and plain numpy defaults to int64; GIFTI
    # only stores int32, so write_gii has to cast them.
    pts, polys = cortex.db.get_surf("S1", "wm", "lh")
    with tempfile.TemporaryDirectory() as tmpdir:
        fnout = os.path.join(tmpdir, "out.gii")
        for dtype in (np.uint32, np.int64):
            write_gii(fnout, pts, polys.astype(dtype))
            pts2, polys2 = read_gii(fnout)
            assert_array_equal(polys, polys2)
            np.testing.assert_allclose(pts, pts2, rtol=1e-6)
