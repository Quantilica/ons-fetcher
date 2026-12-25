"""Pytest configuration and fixtures for ons-fetcher."""

from __future__ import annotations

import pytest

from ons_fetcher import catalog
from ons_fetcher.constants import R1_DATASETS_META


def _fake_keys(s3_dir: str) -> list[dict[str, object]]:
    """Objetos de um diretório do bucket: três por conjunto R1 que o usa."""
    metas = [m for m in R1_DATASETS_META.values() if m["s3_dir"] == s3_dir]
    keys: list[dict[str, object]] = []
    for meta in metas:
        prefix = str(meta["prefix"])
        if meta["granularity"] == "daily":
            # um arquivo por dia, dois dias e dois formatos no primeiro
            keys += [
                {
                    "key": f"dataset/{s3_dir}/{prefix}_2024_01_{dia:02d}.{ext}",
                    "name": f"{prefix}_2024_01_{dia:02d}.{ext}",
                    "size": 10,
                    "last_modified": f"2024-01-{dia:02d}T00:00:00Z",
                }
                for dia, ext in ((5, "parquet"), (5, "csv"), (6, "parquet"))
            ]
            continue
        keys += [
            {
                "key": f"dataset/{s3_dir}/{prefix}_2024.parquet",
                "name": f"{prefix}_2024.parquet",
                "size": 10,
                "last_modified": "2025-01-01T00:00:00Z",
            },
            {
                "key": f"dataset/{s3_dir}/{prefix}_2024_01.parquet",
                "name": f"{prefix}_2024_01.parquet",
                "size": 11,
                "last_modified": "2025-02-01T00:00:00Z",
            },
            {
                "key": f"dataset/{s3_dir}/DicionarioDados_{prefix}.json",
                "name": f"DicionarioDados_{prefix}.json",
                "size": 5,
                "last_modified": "2025-02-01T00:00:00Z",
            },
        ]
    return keys


@pytest.fixture(autouse=True)
def fake_s3(monkeypatch: pytest.MonkeyPatch) -> None:
    """Substitui a listagem do S3 e limpa os caches do catálogo (sem rede)."""
    monkeypatch.setattr(catalog, "_KEYS_CACHE", {})
    monkeypatch.setattr(catalog, "_GROUP_CACHE", {})
    monkeypatch.setattr(
        catalog.OnsClient, "list_dataset_keys", lambda self, s3_dir: _fake_keys(s3_dir)
    )
