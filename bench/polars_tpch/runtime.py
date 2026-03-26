from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import polars as pl


@dataclass(slots=True)
class TPCHContext:
    dataset_root: Path

    def __init__(self, dataset_root: str | Path):
        self.dataset_root = Path(dataset_root)

    def table_path(self, name: str) -> Path:
        directory = self.dataset_root / name
        if directory.is_dir():
            return directory
        file_path = self.dataset_root / f"{name}.parquet"
        if file_path.exists():
            return file_path
        if directory.exists():
            return directory
        raise FileNotFoundError(f"Could not resolve TPC-H table '{name}' under {self.dataset_root}")

    def scan(self, name: str, columns: list[str] | tuple[str, ...] | None = None, **scan_kwargs) -> pl.LazyFrame:
        path = self.table_path(name)
        if path.is_dir():
            pattern = str(path / "*.parquet")
        else:
            pattern = str(path)

        lazyframe = pl.scan_parquet(pattern, **scan_kwargs)
        if columns is not None:
            lazyframe = lazyframe.select(list(columns))
        return lazyframe
