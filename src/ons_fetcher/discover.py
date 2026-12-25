"""Descoberta de conjuntos e períodos novos do ONS em relação ao catálogo estático.

Compara o ``package_search`` do CKAN com :data:`ons_fetcher.catalog.CATALOG` e
com o snapshot de períodos em :mod:`ons_fetcher.catalog_snapshot`:

- pacotes novos no CKAN que o catálogo não conhece;
- pacotes do catálogo que sumiram do CKAN;
- diretórios S3 que mudaram (o diretório vem da URL dos recursos, nunca do slug);
- períodos posteriores ao último do snapshot em conjuntos periódicos (anuais,
  mensais ou mistos). Os conjuntos diários ficam de fora: o catálogo deles não tem
  primeiro nem último dia, os dias vêm da listagem do bucket a cada rodada
  (``list``/``check``/``sync``), e um dia a mais no CKAN é o funcionamento normal,
  nunca uma novidade em relação ao catálogo;
- conjuntos diários parados: o dia mais recente que o CKAN lista é mais antigo que
  hoje menos :data:`DIAS_SEM_PUBLICAR_ALERTA` dias (a fonte parou de publicar).
  Conjunto diário sem nenhum dia listado não é "sem novidades": é falha de leitura
  (``RuntimeError``).
"""

from __future__ import annotations

import datetime as dt
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from typing import Any

from .catalog import CATALOG
from .catalog_snapshot import EXCLUDED, SNAPSHOT
from .client import OnsClient

__all__ = [
    "DIAS_SEM_PUBLICAR_ALERTA",
    "PERIODIC_GRANULARITIES",
    "DiscoverReport",
    "discover",
    "parse_period",
]

#: Um conjunto diário cujo dia mais recente listado é mais antigo que hoje menos
#: estes dias está parado. O ONS publica um arquivo por dia; sete dias cobrem fim de
#: semana, feriado e um atraso curto da fonte sem alertar à toa.
DIAS_SEM_PUBLICAR_ALERTA = 7

#: Granularidades cujo último período o instantâneo guarda. A ``daily`` não está aqui:
#: os dias vêm do bucket, sem instantâneo que envelheça.
PERIODIC_GRANULARITIES = frozenset({"annual", "monthly", "mixed"})

_DATA_EXTS = {"parquet", "csv", "xlsx", "zip"}
_PERIOD_RE = re.compile(
    r"^.*?[_-]?(\d{4})(?:_(\d{2}))?(?:_(\d{2}))?\.(\w+)$",
)
_S3_DIR_RE = re.compile(r"/dataset/([^/]+)/")
_SKIP_HINTS = ("dicionario", "dicion", "metadado")


def parse_period(filename: str) -> str | None:
    """Extrai ``AAAA``, ``AAAA-MM`` ou ``AAAA-MM-DD`` do nome do arquivo."""
    match = _PERIOD_RE.match(filename)
    if not match or not 1990 <= int(match.group(1)) <= 2100:
        return None
    return "-".join(part for part in match.groups()[:3] if part)


@dataclass
class DiscoverReport:
    """Resultado de :func:`discover`."""

    new_packages: list[dict[str, Any]] = field(default_factory=list)
    removed_packages: list[str] = field(default_factory=list)
    moved_dirs: list[dict[str, str]] = field(default_factory=list)
    new_periods: dict[str, list[str]] = field(default_factory=dict)
    stalled_daily: list[dict[str, Any]] = field(default_factory=list)
    known: int = 0

    @property
    def has_changes(self) -> bool:
        """Indica se há algo novo, removido ou movido em relação ao catálogo."""
        return bool(
            self.new_packages
            or self.removed_packages
            or self.moved_dirs
            or self.new_periods
            or self.stalled_daily
        )

    def to_dict(self) -> dict[str, Any]:
        """Converte o relatório em dict serializável."""
        data = asdict(self)
        data["has_changes"] = self.has_changes
        return data


def _data_files(package: dict[str, Any]) -> tuple[str | None, list[str]]:
    """Retorna ``(diretório_s3, nomes_de_arquivos_de_dados)`` de um pacote."""
    dirs: Counter[str] = Counter()
    candidates: list[tuple[str, str]] = []
    for resource in package.get("resources") or []:
        url = str(resource.get("url") or "")
        match = _S3_DIR_RE.search(url)
        if not match:
            continue
        name = url.rsplit("/", 1)[-1]
        if any(h in name.lower() for h in _SKIP_HINTS):
            continue
        if name.rsplit(".", 1)[-1].lower() not in _DATA_EXTS:
            continue
        dirs[match.group(1)] += 1
        candidates.append((match.group(1), name))
    if not dirs:
        return None, []
    top = dirs.most_common(1)[0][0]
    return top, [name for d, name in candidates if d == top]


def _last_day(files: list[str]) -> dt.date | None:
    """Dia mais recente (``AAAA-MM-DD`` válido) entre os nomes de arquivo."""
    days: list[dt.date] = []
    for name in files:
        period = parse_period(name)
        if period is None or period.count("-") != 2:
            continue
        try:
            days.append(dt.date.fromisoformat(period))
        except ValueError:  # data impossível no nome (2026_02_30) não é dia
            continue
    return max(days) if days else None


def discover(
    packages: Iterable[dict[str, Any]] | None = None,
    *,
    client: OnsClient | None = None,
    today: dt.date | None = None,
) -> DiscoverReport:
    """Compara o CKAN do ONS com o catálogo estático.

    Args:
        packages: Pacotes do ``package_search``; se ``None``, consulta o CKAN.
        client: Cliente do ONS (usado só quando ``packages`` é ``None``).
        today: Dia de referência da checagem de conjunto diário parado (injetável
            nos testes); por padrão, a data de hoje.

    Returns:
        DiscoverReport: Pacotes novos/removidos, diretórios movidos, períodos novos e
            conjuntos diários parados.

    Raises:
        RuntimeError: Se o CKAN não devolver pacotes (resposta vazia não é "tudo
            removido") ou se o pacote de um conjunto diário não listar nenhum dia
            (não é "sem novidades": a leitura falhou).
    """
    if packages is None:
        packages = (client or OnsClient()).search_packages(rows=1000)

    by_slug = {str(p["name"]): p for p in packages}
    if not by_slug:
        raise RuntimeError("CKAN do ONS não devolveu pacotes (portal fora do ar?).")
    report = DiscoverReport()
    today = today or dt.date.today()
    limit = today - dt.timedelta(days=DIAS_SEM_PUBLICAR_ALERTA)
    empty_daily: list[str] = []
    ckan_to_slug = {ds.ckan_slug: ds for ds in CATALOG.values()}

    for ckan_slug, package in sorted(by_slug.items()):
        if ckan_slug in EXCLUDED:
            continue
        s3_dir, files = _data_files(package)
        dataset = ckan_to_slug.get(ckan_slug)
        if dataset is None:
            periods = sorted({p for f in files if (p := parse_period(f))})
            report.new_packages.append(
                {
                    "ckan_slug": ckan_slug,
                    "title": package.get("title", ckan_slug),
                    "s3_dir": s3_dir or "",
                    "n_files": len(files),
                    "last_period": periods[-1] if periods else "",
                }
            )
            continue
        report.known += 1
        if s3_dir and s3_dir != dataset.s3_dir:
            report.moved_dirs.append(
                {"ckan_slug": ckan_slug, "catalogo": dataset.s3_dir, "atual": s3_dir}
            )
        if dataset.granularity == "daily":
            last_day = _last_day(files)
            if last_day is None:
                empty_daily.append(ckan_slug)
            elif last_day < limit:
                report.stalled_daily.append(
                    {
                        "ckan_slug": ckan_slug,
                        "ultimo_dia": last_day.isoformat(),
                        "dias_sem_publicar": (today - last_day).days,
                    }
                )
            continue
        if dataset.granularity not in PERIODIC_GRANULARITIES:
            continue
        _, _, last = SNAPSHOT.get(ckan_slug, (0, "", ""))
        if not last:
            continue
        fresh = sorted(
            {
                p
                for f in files
                if (p := parse_period(f)) and p.count("-") == last.count("-")
                if p > last
            }
        )
        if fresh:
            report.new_periods[ckan_slug] = fresh

    if empty_daily:
        raise RuntimeError(
            "o CKAN do ONS não lista nenhum dia (arquivo com AAAA_MM_DD no nome) "
            f"para o conjunto diário {', '.join(sorted(empty_daily))}; não é "
            "'sem novidades', a leitura falhou."
        )
    # dois conjuntos do catálogo podem partilhar o mesmo pacote do CKAN
    report.removed_packages = sorted(
        {ds.ckan_slug for ds in CATALOG.values() if ds.ckan_slug not in by_slug}
    )
    return report
