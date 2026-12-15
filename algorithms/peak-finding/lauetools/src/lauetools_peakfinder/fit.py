"""二维椭圆高斯亚像素拟合 —— 复刻 readmccd.py:920-930, :1027-1085 单 CPU 段。"""
from __future__ import annotations

import numpy as np
from scipy.optimize import curve_fit


def twoD_GaussianCF(imgSize, amp0, center_x, center_y, theta, sigma_x, sigma_y):
    """readmccd.py:920-930 逐行等价；theta 单位为度，内部 deg2rad。"""
    theta = np.deg2rad(theta)
    x = np.arange(0, imgSize, 1, float)
    y = np.arange(0, imgSize, 1, float)
    y = y[:, np.newaxis]
    a = np.cos(theta) * x - np.sin(theta) * y
    b = np.sin(theta) * x + np.cos(theta) * y
    a0 = np.cos(theta) * center_x - np.sin(theta) * center_y
    b0 = np.sin(theta) * center_x + np.cos(theta) * center_y
    g = amp0 * np.exp(
        -(((a - a0) ** 2) / (2 * (sigma_x ** 2))
          + ((b - b0) ** 2) / (2 * (sigma_y ** 2)))
    )
    return g.ravel()


def fit_all_peaks(
    data_bg_sub: np.ndarray,
    peak_coords_aug: np.ndarray,
    fit_peaks_gaussian: int = 1,
) -> np.ndarray:
    """逐峰 curve_fit，返回 (N,6) 的 popt 表。pcov 按源码行为丢弃。"""
    poptimized: list[np.ndarray] = []
    for ii in range(len(peak_coords_aug)):
        px, py, Amp, bs = peak_coords_aug[ii]
        px, py, bs = int(px), int(py), int(bs)
        img = data_bg_sub[py - bs:py + bs, px - bs:px + bs]
        px0, py0 = bs, bs
        Amp = np.max(img[py0 - 1:py0 + 1, px0 - 1:px0 + 1])
        sigmax, sigmay, theta = 1, 1, 0
        imgSize = img.shape[0]
        p = np.asarray(img).astype("float")
        initial_guess = (Amp, px0, py0, theta, sigmax, sigmay)

        if fit_peaks_gaussian == 1:
            popt, _ = curve_fit(twoD_GaussianCF, imgSize, np.ravel(p), p0=initial_guess)
        elif fit_peaks_gaussian == 2:
            popt, _ = curve_fit(
                twoD_GaussianCF, imgSize, np.ravel(p), p0=initial_guess,
                bounds=((10, 1, 1, -90, 0.5, 0.5),
                        (1e6, imgSize - 1, imgSize - 1, 90, 5, 5)),
            )
        elif fit_peaks_gaussian == 3:
            popt, _ = curve_fit(
                twoD_GaussianCF, imgSize, np.ravel(p), p0=initial_guess,
                bounds=((10, bs - 1.5, bs - 1.5, -90, 0.5, 0.5),
                        (1e6, bs + 1.5, bs + 1.5, 90, 3, 3)),
            )
        else:
            raise ValueError("fit_peaks_gaussian must be 1, 2 or 3")
        poptimized.append(popt)

    assert len(poptimized) == len(peak_coords_aug)
    return np.asarray(poptimized)


def build_peak_table(
    poptimized: np.ndarray,
    peak_coords_aug: np.ndarray,
) -> np.ndarray:
    """组装未排序 (N,10) tabpeak；后 4 列源码硬编码 0。"""
    poptimized = np.asarray(poptimized)
    tabpeak = np.zeros((len(poptimized), 10))
    for ii in range(len(poptimized)):
        px0, py0, _, bs = peak_coords_aug[ii]
        tabpeak[ii, 0] = poptimized[ii, 1] + px0 - bs + 1
        tabpeak[ii, 1] = poptimized[ii, 2] + py0 - bs + 1
        tabpeak[ii, 2] = poptimized[ii, 0]
        tabpeak[ii, 3] = poptimized[ii, 4]
        tabpeak[ii, 4] = poptimized[ii, 5]
        tabpeak[ii, 5] = poptimized[ii, 3]
    return tabpeak
