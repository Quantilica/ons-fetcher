"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import datetime as dt
import functools
import json
import logging
from pathlib import Path
from typing import Any

import typer
from quantilica.cli.sdk import (
    LISTING_ERROR_REASON,
    CheckPlanItem,
    FetcherApp,
    make_resolve_groups,
)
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
# Quantas causas a mensagem de erro de um grupo cita (o log traz todas).
MAX_CAUSAS_NO_ERRO = 5

LISTING_ERROR_TYPE = "listing-error"
# Verdadeiro só dentro do ``check`` (ver ``_tolerar_falha_de_descoberta``): lá cada
# conjunto cuja descoberta falhou vira uma entrada sentinela, que o ``check_entry``
# devolve como ``skip-unavailable``/``listing-error``. No ``sync`` direto a falha
# vira o erro ``descoberta:<grupo>`` do ``download_datasets``.
_TOLERANT_LISTING = False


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
    objetos do bucket deixaram de casar o padrão do catálogo, ou listagem do bucket
    que falhou) aparecer: sem isso o conjunto virava lista vazia e o ``sync`` saía 0.

    - ``sync`` direto: soma ao resultado um erro ``descoberta:<grupo>`` com as causas.
    - ``check``: cada falha vira um item ``skip-unavailable``/``listing-error`` do
      plano (o ``check`` sai 0 e grava o plano dos demais); o ``sync --from-plan``
      do host conta o item como erro.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        #: grupo -> falhas de descoberta vistas ao listar os grupos pedidos.
        self._falhas_descoberta: dict[str, list[str]] = {}
        self.list_datasets = self.listar_grupo

    def listar_grupo(self, group: str) -> list[dict[str, Any]]:
        """``list_datasets`` que registra as falhas de descoberta do grupo pedido."""
        entries = list_datasets(group)
        for canon in expand_group(group):
            registros = group_failure_records(canon)
            if not registros:
                self._falhas_descoberta.pop(canon, None)
                continue
            if _TOLERANT_LISTING:
                entries = [*entries, *(_sentinela(canon, r) for r in registros)]
            else:
                self._falhas_descoberta[canon] = [str(r) for r in registros]
        return entries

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

    def check_entry(self, entry: dict[str, Any], output_dir: Path) -> CheckPlanItem:
        """Veredito do host; a sentinela de descoberta vira ``listing-error``."""
        if entry.get("type") == LISTING_ERROR_TYPE:
            # Sobrevive à reclassificação do plano (``skip-unavailable`` é mantido)
            # e é contado como erro pelo ``sync --from-plan``.
            return CheckPlanItem(
                dataset=str(entry.get("group") or "datasets"),
                id=str(entry.get("id", "unknown")),
                url=str(entry.get("url", "")),
                partition=None,
                local_path="",
                remote_etag=None,
                remote_last_modified=None,
                remote_size=None,
                local_exists=False,
                action="skip-unavailable",
                reason=LISTING_ERROR_REASON,
                entry=dict(entry),
            )
        return super().check_entry(entry, output_dir)


def _sentinela(grupo: str, falha: Any) -> dict[str, Any]:
    """Entrada sentinela de uma descoberta que falhou (vai ao plano do ``check``)."""
    return {
        "id": f"{LISTING_ERROR_TYPE}:{grupo}:{falha.item}",
        "group": grupo,
        "dataset": grupo,
        "url": falha.url,
        "type": LISTING_ERROR_TYPE,
        "error": falha.error,
        "error_class": falha.error_class,
    }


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


def _tolerar_falha_de_descoberta(callback: Any) -> Any:
    """Roda o ``check`` do host com a falha de descoberta tolerada.

    O ``check`` é a primeira etapa da coleta em modo de plano: se um conjunto cujo
    prefixo mudou de nome (ou uma listagem do bucket que falha) derrubasse o
    ``check``, não haveria plano e a coleta cairia no ``sync`` completo. Com a
    tolerância, a falha vira um item ``skip-unavailable``/``listing-error`` e uma
    linha ERROR no log; o plano dos demais conjuntos é gravado e o
    ``sync --from-plan`` conta a falha nos erros (saída 3 ou 1).
    """

    @functools.wraps(callback)
    def _wrapper(*args: Any, **kwargs: Any) -> Any:
        global _TOLERANT_LISTING
        anterior, _TOLERANT_LISTING = _TOLERANT_LISTING, True
        try:
            with tolerate_listing_failures():
                return callback(*args, **kwargs)
        finally:
            _TOLERANT_LISTING = anterior

    return _wrapper


for _info in fetcher.app.registered_commands:
    if _info.name == "check" and _info.callback is not None:
        _info.callback = _tolerar_falha_de_descoberta(_info.callback)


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
