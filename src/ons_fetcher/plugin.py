"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import datetime as dt
import json
import logging
from pathlib import Path
from typing import Any

import typer
from quantilica.cli.discovery import DiscoveryFailure, DiscoverySpec
from quantilica.cli.sdk import FetcherApp, make_resolve_groups
from quantilica.cli.ui import get_console
from quantilica.core.lazy_convert import lazy_lake_convert
from quantilica.core.registry import FetcherInfo
from quantilica.core.sync import FreshnessPolicy

from .catalog import (
    GROUP_ALIASES,
    GROUPS,
    catalog_rows,
    expand_group,
    group_failure_records,
    list_datasets,
    tolerate_listing_failures,
)
from .storage import DataRepository

console = get_console()
logger = logging.getLogger(__name__)

# Grupos só de catálogo (sem conjunto R1 para baixar): vazios por desenho. Os que
# baixam ficam de fora: se esvaziarem, é falha da fonte.
EXPECTED_EMPTY_GROUPS = (
    "programacao",
    "indicadores",
    "estudos-gt-novomodelo-ct-pmo-pld",
)


def _out(text: str) -> None:
    """Imprime texto literal no console Rich compartilhado (sem markup/quebra)."""
    console.print(text, markup=False, highlight=False, emoji=False, soft_wrap=True)


resolve_groups = make_resolve_groups(GROUPS, GROUP_ALIASES)


def path_builder(
    output_dir: Path, entry: dict[str, Any], last_modified: dt.date | None
) -> Path:
    """Build local storage path for a dataset entry."""
    return DataRepository(output_dir).path_for_entry(entry, last_modified=last_modified)


fetcher = FetcherApp(
    name="ons",
    help="Coletor e conversor Lake Hive de dados abertos do ONS",
    info=FetcherInfo(
        id="ons",
        nome="ONS - Dados Abertos",
        orgao="Operador Nacional do Sistema Elétrico (ONS)",
        licenca="Creative Commons Atribuição (CC BY)",
        homepage="https://dados.ons.org.br",
        cadencia="daily",
        dominio="energia",
    ),
    groups_dict=GROUPS,
    aliases_dict=GROUP_ALIASES,
    list_datasets=list_datasets,
    path_builder=path_builder,
    default_output=Path("/data/ons"),
    freshness_policy=FreshnessPolicy.HEAD_OR_MANIFEST,
    expected_empty_groups=EXPECTED_EMPTY_GROUPS,
)


def _falhas_de_descoberta(grupo: str) -> list[DiscoveryFailure]:
    """Falhas da última listagem do grupo, no formato do gancho do host.

    Objetos do bucket que deixaram de casar o padrão do catálogo, ou listagem que
    falhou (no ``check``): sem o gancho o conjunto virava lista vazia e o ``sync``
    saía 0.
    """
    return [
        DiscoveryFailure(
            group=grupo,
            item=f.item,
            error=f.error,
            url=f.url,
            error_class=f.error_class,
        )
        for f in group_failure_records(grupo)
    ]


# No ``check``, a listagem do bucket que falha vira falha registrada em vez de
# levantar: o plano dos demais conjuntos é gravado.
fetcher.discovery_report(
    DiscoverySpec(
        failures=_falhas_de_descoberta,
        groups=expand_group,
        tolerate=tolerate_listing_failures,
    )
)


convert = lazy_lake_convert(
    "ons_fetcher",
    install_name="ons",
    doc="Converte arquivos brutos de ons para o lake Hive (Parquet).",
)


def catalogo(
    grupo: str | None = typer.Argument(None, help="Grupo, alias ou macro-alias"),
    tier: str | None = typer.Option(None, help="r1 (baixa hoje) ou listed"),
    as_json: bool = typer.Option(False, "--json", help="Saída em JSON"),
) -> None:
    """Mostra o catálogo completo de conjuntos (R1 e listados, sem rede)."""
    rows = catalog_rows(grupo, tier)
    if as_json:
        _out(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for row in rows:
        _out(
            f"{row['group']:<12} {row['tier']:<6} {row['granularity']:<9} "
            f"{row['slug']}  ({row['s3_dir']})"
        )
    n_r1 = sum(1 for r in rows if r["tier"] == "r1")
    _out(f"\n{len(rows)} conjunto(s): {n_r1} R1, {len(rows) - n_r1} listados.")


def discover_cmd(
    as_json: bool = typer.Option(False, "--json", help="Saída em JSON"),
    fail_on_change: bool = typer.Option(
        False, "--fail-on-change", help="Sai com código 1 se houver novidade"
    ),
) -> None:
    """Detecta conjuntos e períodos novos do ONS em relação ao catálogo."""
    from .discover import discover

    try:
        report = discover()
    except Exception as exc:  # noqa: BLE001 - falha é erro, nunca "sem novidades"
        _out(f"Não consegui ler o CKAN do ONS: {type(exc).__name__}: {exc}")
        raise typer.Exit(2) from None
    if as_json:
        _out(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        _out(f"{report.known} conjunto(s) do catálogo encontrados no CKAN.")
        for pkg in report.new_packages:
            _out(f"NOVO     {pkg['ckan_slug']} ({pkg['s3_dir']}): {pkg['title']}")
        for slug in report.removed_packages:
            _out(f"REMOVIDO {slug}")
        for moved in report.moved_dirs:
            _out(
                f"MOVIDO   {moved['ckan_slug']}: "
                f"{moved['catalogo']} -> {moved['atual']}"
            )
        for slug, periods in report.new_periods.items():
            _out(f"PERÍODOS {slug}: {periods[0]} .. {periods[-1]} ({len(periods)})")
        for stalled in report.stalled_daily:
            _out(
                f"DIÁRIO PARADO {stalled['ckan_slug']}: último dia listado "
                f"{stalled['ultimo_dia']} ({stalled['dias_sem_publicar']} dias sem "
                "publicar)"
            )
        if not report.has_changes:
            _out("Sem novidades em relação ao catálogo.")
    if fail_on_change and report.has_changes:
        raise typer.Exit(1)


fetcher.attach_command(catalogo, name="catalogo")
fetcher.attach_command(discover_cmd, name="discover")
fetcher.command_convert(convert)
fetcher.command_pipeline(convert)


app = fetcher.app
