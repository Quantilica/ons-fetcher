"""Tests for ons-fetcher catalog (sem rede)."""

from __future__ import annotations

import pytest

from ons_fetcher.catalog import GROUP_ALIASES, GROUPS, list_datasets


def test_granularidade_anual_e_mensal() -> None:
    """Anual casa <prefix>_<ano>; mensal casa <prefix>_<ano>_<mes>."""
    anual = list_datasets("carga")
    ids = {e["id"] for e in anual}
    assert "carga-energia_2024" in ids

    geracao = list_datasets("geracao")
    mensal = [e for e in geracao if e["id"] == "fator-capacidade-2_2024_01"]
    assert mensal
    assert mensal[0]["url"].endswith("_2024_01.parquet")
    assert mensal[0]["month"] == 1


def test_estatico_ignora_dicionario() -> None:
    """Cadastros usam o objeto de dados, nunca o dicionário."""
    cadastros = list_datasets("cadastros")
    assert cadastros
    for entry in cadastros:
        assert "Dicionario" not in entry["url"]
        assert entry["url"].startswith("https://ons-aws-prod-opendata")


def test_list_datasets_por_grupo_e_alias() -> None:
    """Grupos e aliases válidos respondem; inválido levanta ValueError."""
    for group in GROUPS:
        assert isinstance(list_datasets(group), list)
    for alias in GROUP_ALIASES:
        assert isinstance(list_datasets(alias), list)
    with pytest.raises(ValueError, match="Grupo desconhecido"):
        list_datasets("grupo_inexistente_xyz")


def _fake_keys(prefix_anual: str, prefix_mensal: str, anuais, mensais):
    nomes = [f"{prefix_anual}_{y}.{e}" for y in anuais for e in ("csv", "parquet")]
    nomes += [
        f"{prefix_mensal}_{y}_{m:02d}.{e}"
        for (y, m) in mensais
        for e in ("csv", "parquet")
    ]
    nomes.append("DicionarioDados_X.json")
    return [{"name": n, "size": 10} for n in nomes]


def test_granularidade_mista_cobre_as_duas_faixas(monkeypatch) -> None:
    """geracao-usina-2 e fator-capacidade-2: anual ate 2021 + mensal desde 2022."""
    from ons_fetcher import catalog

    mensais = [(2022, 1), (2022, 2), (2026, 11)]
    dados = {
        "geracao_usina_2_ho": _fake_keys(
            "GERACAO_USINA-2", "GERACAO_USINA-2", (2020, 2021), mensais
        ),
        "fator_capacidade_2_di": _fake_keys(
            "FATOR_CAPACIDADE", "FATOR_CAPACIDADE-2", (2009, 2021), mensais
        ),
    }
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: dados[s3_dir])
    catalog._GROUP_CACHE.clear()
    try:
        entries = catalog.list_datasets("geracao")
    finally:
        catalog._GROUP_CACHE.clear()
    por_id = {e["id"]: e for e in entries}

    for slug in ("geracao-usina-2", "fator-capacidade-2"):
        assert f"{slug}_2021" in por_id  # faixa anual
        assert f"{slug}_2022_01" in por_id  # faixa mensal
        assert f"{slug}_2026_11" in por_id
        assert por_id[f"{slug}_2021"]["month"] is None
        assert por_id[f"{slug}_2022_01"]["month"] == 1
    assert por_id["fator-capacidade-2_2009"]["url"].endswith(
        "/FATOR_CAPACIDADE_2009.parquet"
    )
    assert por_id["fator-capacidade-2_2022_02"]["url"].endswith(
        "/FATOR_CAPACIDADE-2_2022_02.parquet"
    )
    # ids unicos e um formato por periodo
    assert len(por_id) == len(entries)


def _objs(*nomes: str) -> list[dict]:
    return [{"name": n, "size": 10} for n in nomes]


def test_objetos_que_nao_casam_o_padrao_vao_a_warning(
    monkeypatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Contagem e até 5 exemplos dos objetos do prefixo que o padrão não pega."""
    from ons_fetcher import catalog

    renomeados = [f"CARGA_ENERGIA_DIARIA_{y}.parquet" for y in range(2018, 2026)]
    dados = _objs("CARGA_ENERGIA_2024.parquet", "DicionarioDados_X.json", *renomeados)
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: dados)
    meta = catalog.R1_DATASETS_META["carga-energia"]
    falhas: list[str] = []
    with caplog.at_level("WARNING", logger="ons_fetcher.catalog"):
        entradas = catalog._entries_for_dataset("carga-energia", meta, falhas)
    assert [e.id for e in entradas] == ["carga-energia_2024"]
    assert falhas == []  # um arquivo casou: é aviso, não falha
    (aviso,) = [r.getMessage() for r in caplog.records if "não casam" in r.getMessage()]
    assert "8 objeto(s)" in aviso
    assert "CARGA_ENERGIA_DIARIA_2018.parquet" in aviso
    assert "(+3)" in aviso  # 8 objetos, 5 exemplos
    assert "DicionarioDados" not in aviso  # dicionário é ignorado por desenho


def test_dataset_sem_arquivo_com_prefixo_cheio_e_falha_de_descoberta(
    monkeypatch, caplog: pytest.LogCaptureFixture
) -> None:
    from ons_fetcher import catalog

    dados = _objs("CARGA_DIARIA_2023.parquet", "CARGA_DIARIA_2024.parquet")
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: dados)
    meta = catalog.R1_DATASETS_META["carga-energia"]
    falhas: list[str] = []
    with caplog.at_level("WARNING", logger="ons_fetcher.catalog"):
        entradas = catalog._entries_for_dataset("carga-energia", meta, falhas)
    assert entradas == []
    (falha,) = falhas
    assert falha.item == "carga-energia"
    assert falha.error_class == "PadraoNaoCasa"
    assert "dataset/carga_energia_di/ tem 2 objeto(s) de dados" in falha.error
    assert "CARGA_DIARIA_2023.parquet" in falha.error
    assert falha.url.endswith("/carga_energia_di/")
    assert any(r.levelname == "ERROR" for r in caplog.records)


def test_dataset_com_prefixo_vazio_nao_e_falha(
    monkeypatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Sem nenhum objeto no prefixo não há o que ter renomeado: só aviso."""
    from ons_fetcher import catalog

    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: [])
    meta = catalog.R1_DATASETS_META["carga-energia"]
    falhas: list[str] = []
    with caplog.at_level("WARNING", logger="ons_fetcher.catalog"):
        assert catalog._entries_for_dataset("carga-energia", meta, falhas) == []
    assert falhas == []
    assert any("não tem nenhum objeto" in r.getMessage() for r in caplog.records)


def test_estatico_sem_o_prefixo_avisa_o_fallback_para_o_maior(
    monkeypatch, caplog: pytest.LogCaptureFixture
) -> None:
    from ons_fetcher import catalog

    dados = [
        {"name": "NOVO_NOME_MENSAL.csv", "size": 90},
        {"name": "OUTRO.csv", "size": 5},
    ]
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: dados)
    meta = catalog.R1_DATASETS_META["carga-mensal"]
    falhas: list[str] = []
    with caplog.at_level("WARNING", logger="ons_fetcher.catalog"):
        entradas = catalog._entries_for_dataset("carga-mensal", meta, falhas)
    assert [e.url.rsplit("/", 1)[-1] for e in entradas] == ["NOVO_NOME_MENSAL.csv"]
    assert falhas == []
    assert any("nenhum objeto" in r.getMessage() for r in caplog.records)


def test_estatico_com_o_prefixo_avisa_os_objetos_de_fora(
    monkeypatch, caplog: pytest.LogCaptureFixture
) -> None:
    from ons_fetcher import catalog

    dados = _objs("CARGA_MENSAL.parquet", "CARGA_MENSAL.csv", "ESTRANHO.csv")
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: dados)
    meta = catalog.R1_DATASETS_META["carga-mensal"]
    with caplog.at_level("WARNING", logger="ons_fetcher.catalog"):
        entradas = catalog._entries_for_dataset("carga-mensal", meta, [])
    assert [e.ext for e in entradas] == ["parquet"]
    (aviso,) = [r.getMessage() for r in caplog.records if "não casam" in r.getMessage()]
    assert "1 objeto(s)" in aviso and "ESTRANHO.csv" in aviso


def test_dados_que_casam_nao_geram_aviso_nem_falha(
    monkeypatch, caplog: pytest.LogCaptureFixture
) -> None:
    from ons_fetcher import catalog

    dados = _objs(
        "CARGA_ENERGIA_2023.parquet",
        "CARGA_ENERGIA_2023.csv",
        "CARGA_ENERGIA_2024.parquet",
        "Dicionario_CARGA.json",
    )
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: dados)
    meta = catalog.R1_DATASETS_META["carga-energia"]
    falhas: list[str] = []
    with caplog.at_level("WARNING", logger="ons_fetcher.catalog"):
        entradas = catalog._entries_for_dataset("carga-energia", meta, falhas)
    assert len(entradas) == 2
    assert falhas == []
    assert not [r for r in caplog.records if r.levelno >= 30]


def test_grupo_com_falha_de_descoberta_nao_vai_ao_cache(monkeypatch) -> None:
    import conftest

    from ons_fetcher import catalog

    estado = {"quebrado": True}

    def keys(s3_dir: str) -> list[dict]:
        if estado["quebrado"] and s3_dir == "carga_energia_di":
            return _objs("CARGA_DIARIA_2024.parquet")
        return conftest._fake_keys(s3_dir)

    monkeypatch.setattr(catalog, "_keys", keys)
    entradas = catalog.list_datasets("carga")
    assert "carga-energia_2024" not in {e["id"] for e in entradas}
    assert "carga" not in catalog._GROUP_CACHE
    (falha,) = catalog.group_failures("carga")
    assert falha.startswith("carga-energia: PadraoNaoCasa: ")
    assert catalog.group_failures("hidrologia") == []

    estado["quebrado"] = False  # a fonte volta ao normal: a falha some
    entradas = catalog.list_datasets("carga")
    assert "carga-energia_2024" in {e["id"] for e in entradas}
    assert catalog.group_failures("carga") == []
    assert "carga" in catalog._GROUP_CACHE


def test_pasta_so_com_dicionario_nao_e_falha(
    monkeypatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Dicionário e metadados são ignorados: sem dado não há o que renomear."""
    from ons_fetcher import catalog

    dados = _objs("DicionarioDados_CARGA.json", "Metadados_CARGA.json")
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: dados)
    meta = catalog.R1_DATASETS_META["carga-energia"]
    falhas: list = []
    with caplog.at_level("WARNING", logger="ons_fetcher.catalog"):
        assert catalog._entries_for_dataset("carga-energia", meta, falhas) == []
    assert falhas == []
    assert any("nenhum objeto de dados" in r.getMessage() for r in caplog.records)


def test_listagem_do_bucket_que_falha_levanta_fora_do_check(monkeypatch) -> None:
    from ons_fetcher import catalog

    def keys(s3_dir: str) -> list[dict]:
        if s3_dir == "carga_energia_di":
            raise RuntimeError("HTTP 503 do bucket")
        import conftest

        return conftest._fake_keys(s3_dir)

    monkeypatch.setattr(catalog, "_keys", keys)
    with pytest.raises(catalog.CatalogListingError):
        catalog.list_datasets("carga")


def test_listagem_do_bucket_que_falha_vira_falha_registrada_no_check(
    monkeypatch,
) -> None:
    import conftest

    from ons_fetcher import catalog

    def keys(s3_dir: str) -> list[dict]:
        if s3_dir == "carga_energia_di":
            raise RuntimeError("HTTP 503 do bucket")
        return conftest._fake_keys(s3_dir)

    monkeypatch.setattr(catalog, "_keys", keys)
    with catalog.tolerate_listing_failures():
        entradas = catalog.list_datasets("carga")
    assert "carga-energia_2024" not in {e["id"] for e in entradas}
    assert "curva-carga_2024" in {e["id"] for e in entradas}  # os outros seguem
    (falha,) = catalog.group_failure_records("carga")
    assert (falha.item, falha.error_class) == ("carga-energia", "RuntimeError")
    assert "503" in falha.error
    assert "carga" not in catalog._GROUP_CACHE
    assert catalog._TOLERANT_LISTING is False  # restaurada
