"""纯数组寻峰流水线：readmccd.peaksearch_skimage 的算法段，无 IO / GUI。"""
from __future__ import annotations

import numpy as np

from . import background as _bg
from . import detect as _det
from . import fit as _fit
from .config import PeakFinderConfig
from .models import (
    Peak, PeakList, UNCERTAINTY_UNAVAILABLE, UPSTREAM_TABLE_COLUMNS,
)

SOURCE = {
    "package": "LaueTools",
    "version": "3.2.22",
    "function": "readmccd.peaksearch_skimage",
    "source_lines": "947-1092",
    "repository": "https://github.com/BM32ESRF/lauetools",
    "commit": "NOT VERIFIED",
}


def _build_peak_list(
    native_table: np.ndarray,
    native_candidates: np.ndarray,
    cfg: PeakFinderConfig,
) -> PeakList:
    peaks = tuple(
        Peak(
            peak_id=i,
            x=float(row[0]),
            y=float(row[1]),
            intensity=float(row[2]),
            sigma_x=float(row[3]),
            sigma_y=float(row[4]),
            angle_deg=float(row[5]),
            native_row=tuple(float(v) for v in row),
        )
        for i, row in enumerate(native_table)
    )
    return PeakList(
        peaks=peaks,
        metadata={
            "source": SOURCE,
            "config": cfg.to_dict(),
            "native_candidates": np.asarray(native_candidates),
            "table_columns": UPSTREAM_TABLE_COLUMNS,
        },
        warnings=(UNCERTAINTY_UNAVAILABLE,),
    )


def run(image: np.ndarray, config: PeakFinderConfig | None = None) -> PeakList:
    cfg = config or PeakFinderConfig()
    cfg.validate()

    data_bg_sub = _bg.compute_background_subtracted(
        image,
        ccd_label=cfg.ccd_label,
        boxsizefilter=cfg.boxsizefilter,
        saturation_level=cfg.saturation_level,
    )

    coords = _det.detect_candidates(
        data_bg_sub,
        min_dist=cfg.min_dist,
        pkid_threshold=cfg.pkid_threshold,
        exclude_border=cfg.exclude_border,
    )

    if len(coords) == 0:
        # 上游此分支 tabIsorted 未定义；这里显式返回空表（唯一健壮性差异）。
        return _build_peak_list(
            np.zeros((0, 10)), np.zeros((0, 4)), cfg
        )

    intensity, boxsize = _det.collect_intensity_boxsize(
        data_bg_sub, coords, bs=cfg.bs
    )
    peak_coords_aug = np.hstack((coords, intensity, boxsize))

    if cfg.fit_peaks_gaussian == 0:
        tabpeak = np.zeros((len(peak_coords_aug), 10))
        for ii in range(len(peak_coords_aug)):
            tabpeak[ii, 0] = peak_coords_aug[ii, 0] + 1
            tabpeak[ii, 1] = peak_coords_aug[ii, 1] + 1
            tabpeak[ii, 2] = peak_coords_aug[ii, 2]
    else:
        popt = _fit.fit_all_peaks(
            data_bg_sub, peak_coords_aug, cfg.fit_peaks_gaussian
        )
        tabpeak = _fit.build_peak_table(popt, peak_coords_aug)

    intense_rank = np.argsort(tabpeak[:, 2])[::-1]
    native_table = tabpeak[intense_rank]
    return _build_peak_list(native_table, peak_coords_aug, cfg)
