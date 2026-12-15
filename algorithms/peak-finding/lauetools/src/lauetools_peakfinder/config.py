"""寻峰参数配置；字段与 LaueTools 3.2.22 peaksearch_skimage 一一对应。"""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class PeakFinderConfig:
    min_dist: int = 10
    pkid_threshold: int = 5
    bs: int = 6
    fit_peaks_gaussian: int = 1
    ccd_label: str = "sCMOS"
    boxsizefilter: int = 10
    saturation_level: float = 65535
    exclude_border: int = 10
    npixels: int = 0
    use_multiprocessing: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    def validate(self) -> None:
        if self.fit_peaks_gaussian not in (0, 1, 2, 3):
            raise ValueError("fit_peaks_gaussian must be 0, 1, 2 or 3")
        if self.npixels != 0:
            raise NotImplementedError(
                "npixels != 0 band rejection is not extracted; upstream default is 0"
            )
        if self.use_multiprocessing:
            raise NotImplementedError(
                "multiprocessing branch is not extracted; single-CPU path is the verified baseline"
            )
