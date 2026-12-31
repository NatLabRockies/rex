# -*- coding: utf-8 -*-
"""
pytests for resource handlers
"""
import h5py
import numpy as np
import os
import pytest

from rex import TESTDATADIR
from rex.renewable_resource import NSRDB
from rex.resource import ResourceDataset


def get_baseline(path, dset, ds_slice):
    """
    Extract baseline data
    """
    with h5py.File(path, mode='r') as f:
        arr = f[dset][...]

    return arr[ds_slice]


@pytest.mark.parametrize('ds_slice',
                         [(slice(None), list(range(5, 100, 20))),
                          (slice(None), [23, 24, 27, 21, 1, 2, 7, 5]),
                          (list(range(8)), [23, 24, 27, 21, 1, 2, 7, 5]),
                          ([230, 240, 270, 210, 1, 2, 7, 5],
                           [23, 24, 27, 21, 1, 2, 7, 5]),
                          (10, [23, 24, 27, 21, 1, 2, 7, 5]),
                          ([230, 240, 270, 210, 1, 2, 7, 5], slice(None)),
                          ([230, 240, 270, 210, 1, 2, 7, 5], list(range(8))),
                          ([230, 240, 270, 210, 1, 2, 7, 5], 10),
                          (10, 10),
                          (list(range(5)), list(range(5)))])
def test_2d_list_gets(ds_slice):
    """
    Test advanced list gets
    """
    path = os.path.join(TESTDATADIR, 'nsrdb/nsrdb_wspd_chunked_2012.h5')
    dset = 'wind_speed'
    baseline = get_baseline(path, dset, ds_slice)

    with NSRDB(path, unscale=False) as f:
        dset_slice = (dset, ) + ds_slice
        test = f[dset_slice]

    assert np.allclose(baseline, test)


@pytest.mark.parametrize('ds_slice',
                         [(slice(None), list(range(5))),
                          (slice(None), [2, 3, 1, 4]),
                          (list(range(4)), [2, 3, 1, 4]),
                          (9, [2, 3, 1, 4]),
                          ([2, 3, 1, 4], 9),
                          (slice(None), [2, 3, 1, 4], 9),
                          (9, [2, 3, 1, 4], 9),
                          (9, [2, 3, 1, 4], 9, [2, 3, 1, 4]),
                          (9, [2, 3, 1, 4], slice(None), [2, 3, 1, 4]),
                          (9, [2, 3, 1, 4], slice(None), 7),
                          ([2, 3, 1, 4], [2, 3, 1, 4], [2, 3, 1, 4], 8),
                          ([2, 3, 1, 4], [2, 3, 1, 4], [2, 3, 1, 4],
                           [2, 3, 1, 4]),
                          ([2, 3, 1, 4], 8, [2, 3, 1, 4], 8),
                          (slice(None), slice(None), slice(None),
                           [2, 3, 1, 4]),
                          # These fail due to a numpy bug
                          # (8, slice(None), slice(None), [2, 3, 1, 4]),
                          # (slice(None), [2, 3, 1, 4], slice(None), 8),
                          ])
def test_4d_list_gets(ds_slice):
    """
    Test advanced list gets
    """
    path = os.path.join(TESTDATADIR, 'wave/test_virutal_buoy.h5')
    dset = 'directional_wave_spectrum'
    baseline = get_baseline(path, dset, ds_slice)
    with NSRDB(path, unscale=False) as f:
        dset_slice = (dset, ) + ds_slice
        test = f[dset_slice]

    assert np.allclose(baseline, test)


@pytest.mark.parametrize('rows, max_rows', [
    ([5, 29, 53, 77], 4),
    ([77, 5, 29, 5], 4),  # out of order, missing and repeated samples
    (np.arange(256) % 24 == 5, 11),
    (np.array([255, 7, 23, 7], dtype=np.uint8), 32),
    ([5, 5], 1),
    ([5, 6, 9], 5),
])
def test_contiguous_row_selection(tmp_path, rows, max_rows):
    """Read only rows on the common time grid of a list or mask."""
    data = np.arange(256 * 3, dtype=np.int16).reshape(256, 3)
    reads = []

    class RecordingDataset(h5py.Dataset):
        """Count rows returned by h5py before NumPy indexing."""

        def __getitem__(self, key):
            result = super().__getitem__(key)
            reads.append(len(result))
            return result

    with h5py.File(tmp_path / 'resource.h5', 'w') as h5:
        ds = h5.create_dataset('data', data=data)
        actual = ResourceDataset(RecordingDataset(ds.id))[rows, 1:]

    np.testing.assert_array_equal(actual, data[rows, 1:], strict=True)
    assert sum(reads) <= max_rows


@pytest.mark.parametrize('shape, step', [
    ((256,), 24),
    ((256, 1), 24),
    ((256, 4), 2),
    ((256, 4), 3),
])
def test_keep_contiguous_read_for_narrow_or_dense_data(tmp_path, shape, step):
    """For these inputs a strided read can cost more than the copy."""
    data = np.arange(np.prod(shape)).reshape(shape)
    rows = np.arange(0, shape[0], step)
    keys = []

    class RecordingDataset(h5py.Dataset):
        def __getitem__(self, key):
            keys.append(key)
            return super().__getitem__(key)

    with h5py.File(tmp_path / 'resource.h5', 'w') as h5:
        ds = h5.create_dataset('data', data=data)
        actual = ResourceDataset(RecordingDataset(ds.id))[rows]

    np.testing.assert_array_equal(actual, data[rows], strict=True)
    assert len(keys) == 1
    assert keys[0][0].step is None


def test_index_error():
    """
    test incompatible list IndexError
    """
    path = os.path.join(TESTDATADIR, 'nsrdb/nsrdb_wspd_chunked_2012.h5')
    dset = 'wind_speed'
    with pytest.raises(IndexError):
        bad_slice = (list(range(5)), list(range(10)))
        with NSRDB(path, unscale=False) as f:
            dset_slice = (dset, ) + bad_slice
            f[dset_slice]  # pylint: disable=W0104


def execute_pytest(capture='all', flags='-rapP'):
    """Execute module as pytest with detailed summary report.

    Parameters
    ----------
    capture : str
        Log or stdout/stderr capture option. ex: log (only logger),
        all (includes stdout/stderr)
    flags : str
        Which tests to show logs and results for.
    """

    fname = os.path.basename(__file__)
    pytest.main(['-q', '--show-capture={}'.format(capture), fname, flags])


if __name__ == '__main__':
    execute_pytest()
