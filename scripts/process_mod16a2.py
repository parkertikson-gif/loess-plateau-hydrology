#!/usr/bin/env python3
"""
Download, process, and aggregate MODIS MOD16A2GF ET to 0.5° monthly.

Downloads in batches of ~50 granules with timeout handling to avoid stalls.
Supports resuming from checkpoint if interrupted.

Contributor: Parker Tikson
"""

import os, sys, re, time, shutil, json, signal
import tempfile
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout

import numpy as np
import pandas as pd
import xarray as xr
import earthaccess
from pyhdf.SD import SD, SDC
from pyproj import Transformer

# Force unbuffered output
_builtin_print = print
def print(*a, **kw):
    _builtin_print(*a, **kw)
    sys.stdout.flush()

# ── Configuration ─────────────────────────────────────────────────────────────
LON_MIN, LON_MAX = 100.0, 112.0
LAT_MIN, LAT_MAX = 34.0, 42.0
GRID_RES = 0.5
N_LAT = int((LAT_MAX - LAT_MIN) / GRID_RES)
N_LON = int((LON_MAX - LON_MIN) / GRID_RES)
MODIS_SINUS_CRS = '+proj=sinu +R=6371007.181 +nadgrids=@null +wktext'
ET_SCALE = 0.1
BATCH_SIZE = 50  # download batch size (avoids stalls on large batches)
DL_TIMEOUT = 180  # timeout per batch in seconds

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / 'data' / 'processed' / 'modis_et_loess_05deg.nc'
CHECKPOINT = ROOT / 'data' / 'processed' / '_mod16_checkpoint.json'

LATS = np.arange(LAT_MIN + GRID_RES / 2, LAT_MAX, GRID_RES)
LONS = np.arange(LON_MIN + GRID_RES / 2, LON_MAX, GRID_RES)

_tile_lookups = {}


def _parse_tile_hv(filename):
    m = re.search(r'\.h(\d{2})v(\d{2})\.', filename)
    return (int(m.group(1)), int(m.group(2))) if m else None


def _parse_doy(filename):
    m = re.search(r'\.A(\d{4})(\d{3})\.', filename)
    return (int(m.group(1)), int(m.group(2))) if m else None


def _build_tile_lookup(hdf_path):
    hdf = SD(str(hdf_path), SDC.READ)
    meta = hdf.attributes()['StructMetadata.0']
    hdf.end()
    ul = re.search(r'UpperLeftPointMtrs=\(([-\d.]+),([-\d.]+)\)', meta)
    lr = re.search(r'LowerRightMtrs=\(([-\d.]+),([-\d.]+)\)', meta)
    ul_x, ul_y = float(ul.group(1)), float(ul.group(2))
    lr_x, lr_y = float(lr.group(1)), float(lr.group(2))
    nrow, ncol = 2400, 2400
    dx = (lr_x - ul_x) / ncol
    dy = (lr_y - ul_y) / nrow
    xs = np.arange(ul_x + dx / 2, lr_x, dx)[:ncol]
    ys = np.arange(ul_y + dy / 2, lr_y, dy)[:nrow]
    XX, YY = np.meshgrid(xs, ys)
    transformer = Transformer.from_crs(MODIS_SINUS_CRS, 'EPSG:4326', always_xy=True)
    lon, lat = transformer.transform(XX.ravel(), YY.ravel())
    lon = lon.reshape(nrow, ncol)
    lat = lat.reshape(nrow, ncol)
    col_idx = np.floor((lon - LON_MIN) / GRID_RES).astype(np.int32)
    row_idx = np.floor((lat - LAT_MIN) / GRID_RES).astype(np.int32)
    valid = (col_idx >= 0) & (col_idx < N_LON) & (row_idx >= 0) & (row_idx < N_LAT)
    return row_idx, col_idx, valid


def read_and_bin_tile(hdf_path):
    fname = Path(hdf_path).name
    hv = _parse_tile_hv(fname)
    if hv not in _tile_lookups:
        _tile_lookups[hv] = _build_tile_lookup(hdf_path)
    row_idx, col_idx, valid = _tile_lookups[hv]

    hdf = SD(str(hdf_path), SDC.READ)
    et_raw = hdf.select('ET_500m')[:, :].astype(np.float32)
    qc = hdf.select('ET_QC_500m')[:, :]
    hdf.end()

    et_raw[(et_raw >= 32700) | (et_raw < 0)] = np.nan
    et_raw *= ET_SCALE
    qc_bits = qc & 0x03
    et_raw[qc_bits >= 2] = np.nan

    mask = valid & ~np.isnan(et_raw)
    ri, ci, vals = row_idx[mask], col_idx[mask], et_raw[mask]
    grid_sum = np.zeros((N_LAT, N_LON), dtype=np.float64)
    grid_cnt = np.zeros((N_LAT, N_LON), dtype=np.int32)
    np.add.at(grid_sum, (ri, ci), vals)
    np.add.at(grid_cnt, (ri, ci), 1)
    return grid_sum, grid_cnt


def download_batch_with_timeout(granules, tmpdir, timeout=180):
    """Download a batch of granules with timeout. Returns list of downloaded paths."""
    import threading
    result = [None]
    exc = [None]

    def _download():
        try:
            result[0] = earthaccess.download(granules, local_path=tmpdir)
        except Exception as e:
            exc[0] = e

    t = threading.Thread(target=_download)
    t.start()
    t.join(timeout=timeout)

    if t.is_alive():
        # Timeout — return whatever was downloaded so far
        existing = list(Path(tmpdir).glob('*.hdf'))
        print(f'    TIMEOUT after {timeout}s — got {len(existing)}/{len(granules)} files')
        return [str(f) for f in existing]

    if exc[0]:
        raise exc[0]

    return result[0] or []


def save_checkpoint(year_done, monthly_data):
    """Save progress checkpoint."""
    ckpt = {
        'years_done': year_done,
        'monthly_data': {
            f'{ym[0]}-{ym[1]:02d}': grids_list
            for ym, grids_list in monthly_data.items()
        }
    }
    # Can't serialize numpy arrays to JSON — save as npz alongside
    npz_path = CHECKPOINT.with_suffix('.npz')
    arrays = {}
    for ym_key, grids in monthly_data.items():
        for i, g in enumerate(grids):
            arrays[f'{ym_key[0]}_{ym_key[1]:02d}_{i}'] = g
    np.savez_compressed(npz_path, **arrays)

    with open(CHECKPOINT, 'w') as f:
        json.dump({'years_done': year_done,
                   'keys': list(arrays.keys())}, f)
    print(f'  Checkpoint saved: {len(year_done)} years done')


def load_checkpoint():
    """Load checkpoint if exists. Returns (years_done, monthly_data) or ([], {})."""
    if not CHECKPOINT.exists():
        return [], defaultdict(list)

    npz_path = CHECKPOINT.with_suffix('.npz')
    if not npz_path.exists():
        return [], defaultdict(list)

    with open(CHECKPOINT) as f:
        ckpt = json.load(f)

    data = np.load(npz_path)
    monthly_data = defaultdict(list)
    for key in ckpt['keys']:
        parts = key.split('_')
        ym = (int(parts[0]), int(parts[1]))
        monthly_data[ym].append(data[key])

    print(f'Resumed from checkpoint: years done = {ckpt["years_done"]}')
    return ckpt['years_done'], monthly_data


def main():
    # Authenticate
    env_path = ROOT / '.env'
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    os.environ[k.strip()] = v.strip()

    auth = earthaccess.login(strategy='environment')
    print(f'Authenticated: {auth.authenticated}')

    if OUT_PATH.exists():
        print(f'Output already exists: {OUT_PATH}')
        return

    # Load checkpoint
    years_done, all_monthly = load_checkpoint()

    t_global = time.time()

    for year in range(2002, 2025):
        if year in years_done:
            print(f'\n── Year {year} ── (cached)')
            continue

        t_year = time.time()
        print(f'\n── Year {year} ──')

        results = earthaccess.search_data(
            short_name='MOD16A2GF', version='061',
            bounding_box=(LON_MIN, LAT_MIN, LON_MAX, LAT_MAX),
            temporal=(f'{year}-01', f'{year}-12'),
            count=1000,
        )
        print(f'  Granules: {len(results)}')
        if not results:
            years_done.append(year)
            continue

        # Download in batches
        tmpdir = tempfile.mkdtemp(prefix=f'mod16_{year}_')
        all_files = []

        for batch_start in range(0, len(results), BATCH_SIZE):
            batch = results[batch_start:batch_start + BATCH_SIZE]
            batch_num = batch_start // BATCH_SIZE + 1
            total_batches = (len(results) + BATCH_SIZE - 1) // BATCH_SIZE

            try:
                files = download_batch_with_timeout(batch, tmpdir, timeout=DL_TIMEOUT)
                all_files.extend(files)
                mb = sum(os.path.getsize(f) / 1e6 for f in files if os.path.exists(f))
                print(f'  Batch {batch_num}/{total_batches}: {len(files)} files ({mb:.0f} MB)')
            except Exception as e:
                print(f'  Batch {batch_num}/{total_batches}: ERROR {e}')
                # Collect any partial downloads
                existing = list(Path(tmpdir).glob('*.hdf'))
                new_files = [str(f) for f in existing if str(f) not in all_files]
                all_files.extend(new_files)

        print(f'  Total downloaded: {len(all_files)} files')

        # Group by composite (year, doy)
        composites = defaultdict(list)
        for f in all_files:
            if not os.path.exists(f):
                continue
            fname = Path(f).name
            yd = _parse_doy(fname)
            if yd:
                composites[yd].append(f)

        # Process each composite
        n_comp = 0
        for (y, doy) in sorted(composites.keys()):
            dt = pd.Timestamp(year=y, month=1, day=1) + pd.Timedelta(days=doy - 1)
            ym = (dt.year, dt.month)

            total_sum = np.zeros((N_LAT, N_LON), dtype=np.float64)
            total_cnt = np.zeros((N_LAT, N_LON), dtype=np.int32)

            for fp in composites[(y, doy)]:
                try:
                    s, c = read_and_bin_tile(fp)
                    total_sum += s
                    total_cnt += c
                except Exception as e:
                    print(f'    WARN: {Path(fp).name}: {e}')

            grid = np.where(total_cnt > 0, total_sum / total_cnt, np.nan)
            all_monthly[ym].append(grid)
            n_comp += 1

        # Delete raw files
        shutil.rmtree(tmpdir, ignore_errors=True)

        years_done.append(year)
        elapsed_year = time.time() - t_year
        elapsed_total = time.time() - t_global
        remaining = (2024 - year) * elapsed_year  # rough estimate
        print(f'  {n_comp} composites processed in {elapsed_year:.0f}s')
        print(f'  Total elapsed: {elapsed_total/60:.1f}min, ~{remaining/60:.0f}min remaining')

        # Save checkpoint every 2 years
        if year % 2 == 1:
            save_checkpoint(years_done, all_monthly)

    # ── Sum 8-day composites → monthly ────────────────────────────────────────
    print('\nBuilding monthly NetCDF...')
    monthly_times, monthly_data = [], []

    for ym in sorted(all_monthly.keys()):
        grids = all_monthly[ym]
        stacked = np.stack(grids, axis=0)
        month_sum = np.nansum(stacked, axis=0)
        month_sum[np.all(np.isnan(stacked), axis=0)] = np.nan
        monthly_times.append(pd.Timestamp(year=ym[0], month=ym[1], day=1))
        monthly_data.append(month_sum)

    da = xr.DataArray(
        np.stack(monthly_data), dims=['time', 'lat', 'lon'],
        coords={'time': pd.DatetimeIndex(monthly_times), 'lat': LATS, 'lon': LONS},
        attrs={
            'long_name': 'Monthly evapotranspiration (MODIS MOD16A2GF)',
            'units': 'mm/month',
            'source': 'MOD16A2GF v061 (NASA LP DAAC)',
            'processing': '500m 8-day sinusoidal → 0.5° monthly via area-mean binning + temporal sum',
            'QA_filter': 'ET_QC bits 0-1: retained good (00) and marginal (01) only',
        },
    )
    ds = da.to_dataset(name='et')
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    ds.to_netcdf(OUT_PATH)

    # Clean up checkpoint
    for f in [CHECKPOINT, CHECKPOINT.with_suffix('.npz')]:
        if f.exists():
            f.unlink()

    total_min = (time.time() - t_global) / 60
    print(f'\nSaved: {OUT_PATH}')
    print(f'Shape: time={len(monthly_times)}, lat={N_LAT}, lon={N_LON}')
    print(f'Time: {monthly_times[0]} – {monthly_times[-1]}')
    print(f'ET range: {float(da.min()):.1f} – {float(da.max()):.1f} mm/month')
    print(f'Total: {total_min:.1f} minutes')


if __name__ == '__main__':
    main()
