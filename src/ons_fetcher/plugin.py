"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import datetime as dt
import json
import logging
from pathlib import Path
from typing import Any

import typer
from quantilica.cli.sdk import CheckPlan, FetcherApp, make_resolve_groups
from quantilica.cli.ui import get_console
from quantilica.core.registry import FetcherInfo
from quantilica.core.sync import FreshnessPolicy

from .catalog import (
    GROUP_ALIASES,
    GROUPS,
    catalog_rows,
    expand_group,
    group_failures,
    list_datasets,
)
from .storage import DataRepository

console = get_console()
logger = logging.getLogger(__name__)

# Grupos só de catálogo (sem conjunto R1 para baixar): vazios por desenho. Os que
# baixam ficam de fora: se esvaziarem, é falha da fonte.
EXPECTED_EMPTY_GROUPS = ("programacao", "indicadores")
# Quantas causas a mensagem de erro de um grupo cita (o log traz todas).
MAX_CAUSAS_NO_ERRO = 5


def _out(text: str) -> None:
    """Imprime texto literal no console Rich compartilhado (sem markup/quebra)."""
    console.print(text, markup=False, highlight=False, emoji=False, soft_wrap=True)


resolve_groups = make_resolve_groups(GROUPS, GROUP_ALIASES)


def path_builder(
    output_dir: Path, entry: dict[str, Any], last_modified: dt.date | None
) -> Path:
    """Build local storage path for a dataset entry."""
    return DataRepository(output_dir).path_for_entry(entry, last_modified=last_modified)


class OnsApp(FetcherApp):
    """``FetcherApp`` do ONS.

    Faz a falha de descoberta (conjunto que ficou sem nenhum arquivo porque os
    objetos do bucket deixaram de casar o padrão do catálogo) contar como erro do
    ``sync``: sem isso o conjunto virava lista vazia e o ``sync`` saía 0.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        #: grupo -> falhas de descoberta vistas ao listar os grupos pedidos.
        self._falhas_descoberta: dict[str, list[str]] = {}
        self.list_datasets = self.listar_grupo

    def listar_grupo(self, group: str) -> list[dict[str, Any]]:
        """``list_datasets`` que anota as falhas de descoberta do grupo pedido."""
        entries = list_datasets(group)
        for canon in expand_group(group):
            falhas = group_failures(canon)
            if falhas:
                self._falhas_descoberta[canon] = falhas
            else:
                self._falhas_descoberta.pop(canon, None)
        return entries

    def check_datasets(
        self,
        entries: list[dict[str, Any]],
        output_dir: Path,
        workers: int = 4,
    ) -> CheckPlan:
        """Verifica o frescor; com falha de descoberta num grupo pedido, sai 1.

        Na coleta em modo de plano o ``check`` e o ``sync --from-plan`` são
        processos separados, e o segundo não lista grupo: a falha de descoberta só
        chega ao código de saída se o ``check`` falhar (e então nenhum plano é
        gravado). Sem plano, o ``sync`` completo conta ``descoberta:<grupo>``.
        """
        falhas, self._falhas_descoberta = self._falhas_descoberta, {}
        if falhas:
            for grupo, causas in sorted(falhas.items()):
                logger.error(
                    "ONS: check abortado, descoberta do grupo %s falhou: %s",
                    grupo,
                    "; ".join(causas),
                )
            raise typer.Exit(1)
        return super().check_datasets(entries, output_dir, workers)

    def download_datasets(
        self,
        entries: list[dict[str, Any]],
        output_dir: Path,
        workers: int = 4,
        *,
        force: bool = False,
    ) -> tuple[int, int, list[tuple[str, str]]]:
        """Baixa as entradas e soma, aos erros, as falhas de descoberta pendentes.

        Cada grupo com falha de descoberta entra como um erro ``descoberta:<grupo>``
        com as causas: o ``sync`` sai 3 (algo baixou) ou 1 (nada baixou) e o
        ``--summary-json`` traz o grupo e a causa.
        """
        falhas, self._falhas_descoberta = self._falhas_descoberta, {}
        downloaded, total, errors = super().download_datasets(
            entries, output_dir, workers, force=force
        )
        erros_descoberta = [
            (f"descoberta:{grupo}", _resumir_causas(causas))
            for grupo, causas in sorted(falhas.items())
        ]
        return downloaded, total + len(erros_descoberta), errors + erros_descoberta


def _resumir_causas(causas: list[str]) -> str:
    """As primeiras causas, separadas por ``; ``, e quantas ficaram de fora."""
    texto = "; ".join(causas[:MAX_CAUSAS_NO_ERRO])
    resto = len(causas) - MAX_CAUSAS_NO_ERRO
    return f"{texto}; (+{resto} falha(s))" if resto > 0 else texto


fetcher = OnsApp(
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


def convert(
    input_dir: Path,
    lake_dir: Path,
    *,
    dataset: list[str] | None = None,
    force: bool = False,
) -> Any:
    """Converte arquivos brutos de ons para o lake Hive (Parquet)."""
    try:
        from ons_fetcher import lake
    except ImportError as exc:
        raise ImportError(
            "Conversão para o lake requer o extra 'analysis'. "
            "Instale com: quantilica install ons --extra analysis"
        ) from exc
    return lake.converter.convert(input_dir, lake_dir, datasets=dataset, force=force)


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

    report = discover()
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
        if not report.has_changes:
            _out("Sem novidades em relação ao catálogo.")
    if fail_on_change and report.has_changes:
        raise typer.Exit(1)


fetcher.attach_command(catalogo, name="catalogo")
fetcher.attach_command(discover_cmd, name="discover")
fetcher.command_convert(convert)
fetcher.command_pipeline(convert)


app = fetcher.app
