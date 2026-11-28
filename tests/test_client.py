"""Tests for OnsClient."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import httpx2
import pytest
from quantilica.core.exceptions import CorruptPayloadError
from quantilica.core.http import HttpClient

from ons_fetcher.client import OnsClient


def test_client_init() -> None:
    client = OnsClient()
    assert client.base_url == "https://dados.ons.org.br"


def test_package_show() -> None:
    client = OnsClient()
    fake_pkg = {"id": "carga-energia", "name": "carga-energia", "resources": []}
    with patch.object(client.ckan, "package_show", return_value=fake_pkg) as mock_show:
        res = client.package_show("carga-energia")
        assert res["id"] == "carga-energia"
        mock_show.assert_called_once_with("carga-energia")


def test_search_packages() -> None:
    client = OnsClient()
    fake_pkgs = [{"id": "carga-energia"}, {"id": "cmo-semanal"}]
    with patch.object(client.ckan, "iter_packages", return_value=iter(fake_pkgs)):
        res = client.search_packages(q="energia")
        assert len(res) == 2
        assert res[0]["id"] == "carga-energia"


def test_pick_package_resources_prefers_parquet() -> None:
    client = OnsClient()
    package = {
        "resources": [
            {
                "id": "r1",
                "name": "CARGA_ENERGIA_2024",
                "format": "CSV",
                "url": "https://s3/CARGA_ENERGIA_2024.csv",
                "size": 5000000,
            },
            {
                "id": "r2",
                "name": "CARGA_ENERGIA_2024",
                "format": "PARQUET",
                "url": "https://s3/CARGA_ENERGIA_2024.parquet",
                "size": 300000,
            },
        ]
    }
    chosen = client.pick_package_resources(package)
    assert len(chosen) == 1
    assert chosen[0]["format"] == "PARQUET"
    assert chosen[0]["id"] == "r2"


def _client_with(handler) -> OnsClient:
    http = HttpClient(
        attempts=1, retry_base_delay=0.0, transport=httpx2.MockTransport(handler)
    )
    return OnsClient(client=http)


def test_download_resource_real_sem_mock_do_core(tmp_path: Path) -> None:
    """A assinatura chama o ``download_with_manifest`` de verdade (sem mock)."""
    body = b"col1;col2\n1;2\n"
    client = _client_with(
        lambda request: httpx2.Response(
            200,
            content=body,
            headers={"Last-Modified": "Wed, 01 Jan 2025 00:00:00 GMT"},
        )
    )
    target = tmp_path / "CARGA_ENERGIA_2024.csv"
    path = client.download_resource(
        "https://s3.test/CARGA_ENERGIA_2024.csv", target, dataset_id="carga-energia"
    )
    assert path == target
    assert target.read_bytes() == body
    manifest = json.loads(
        (tmp_path / "CARGA_ENERGIA_2024.csv.manifest.json").read_text()
    )
    assert manifest["source_id"] == "ons"
    assert manifest["dataset_id"] == "carga-energia"
    assert manifest["producer"] == "ons-fetcher"
    assert manifest["sha256"] == hashlib.sha256(body).hexdigest()


def test_download_resource_rejeita_pagina_de_erro(tmp_path: Path) -> None:
    """HTML com HTTP 200 no lugar do dado não vira arquivo nem manifesto."""
    client = _client_with(
        lambda request: httpx2.Response(
            200, content=b"<html>erro</html>", headers={"Content-Type": "text/html"}
        )
    )
    target = tmp_path / "x.parquet"
    with pytest.raises(CorruptPayloadError):
        client.download_resource("https://s3.test/x.parquet", target, dataset_id="d")
    assert not target.exists()
    assert not (tmp_path / "x.parquet.manifest.json").exists()


def test_cliente_padrao_respeita_ambiente(monkeypatch: pytest.MonkeyPatch) -> None:
    """O cliente de catálogo vem do cliente padrão do host (``QUANTILICA_HTTP_*``)."""
    monkeypatch.setenv("QUANTILICA_HTTP_TIMEOUT", "12")
    monkeypatch.setenv("QUANTILICA_HTTP_ATTEMPTS", "2")
    client = OnsClient()
    assert client.client.timeout == 12.0
    assert client.client.attempts == 2


_LISTAGEM = """<?xml version="1.0" encoding="UTF-8"?>
<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">
  <IsTruncated>false</IsTruncated>
  <Contents><Key>dataset/x/CARGA_2024.parquet</Key><Size>10</Size>
    <LastModified>2025-01-01T00:00:00.000Z</LastModified></Contents>
  <Contents><Key>dataset/x/</Key><Size>0</Size></Contents>
</ListBucketResult>"""


def test_list_dataset_keys_pelo_cliente_injetado(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.undo()  # o conftest troca a listagem por uma falsa; aqui vale a real
    client = _client_with(lambda request: httpx2.Response(200, content=_LISTAGEM))
    (obj,) = client.list_dataset_keys("x")
    assert obj["name"] == "CARGA_2024.parquet"
    assert obj["size"] == 10


def test_search_packages_monta_o_endereco_final_do_ckan_sem_mock() -> None:
    """O endereço do ``package_search`` tem ``/api/3`` uma vez e pagina até o fim.

    Sem simular ``iter_packages``/``_call``: o transporte falso vê a URL real.
    """
    vistos: list[httpx2.URL] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        vistos.append(request.url)
        start = int(request.url.params["start"])
        pacotes = [{"name": f"p{n}"} for n in range(start, min(start + 2, 3))]
        corpo = {"success": True, "result": {"count": 3, "results": pacotes}}
        return httpx2.Response(200, json=corpo)

    pacotes = _client_with(handler).search_packages(rows=2)
    assert [p["name"] for p in pacotes] == ["p0", "p1", "p2"]
    assert [str(u).split("?")[0] for u in vistos] == [
        "https://dados.ons.org.br/api/3/action/package_search"
    ] * 2
    assert [u.params["start"] for u in vistos] == ["0", "2"]


def test_package_show_monta_o_endereco_final_do_ckan_sem_mock() -> None:
    vistos: list[str] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        vistos.append(str(request.url))
        return httpx2.Response(
            200, json={"success": True, "result": {"name": "carga-energia"}}
        )

    pacote = _client_with(handler).package_show("carga-energia")
    assert pacote["name"] == "carga-energia"
    assert vistos == [
        "https://dados.ons.org.br/api/3/action/package_show?id=carga-energia"
    ]
