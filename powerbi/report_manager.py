from enum import Enum, auto
from dataclasses import dataclass, field
from typing import List, Optional, Dict


class ReportType(Enum):
    PAGINATED = auto()
    INTERACTIVE = auto()
    DASHBOARD = auto()
    SCORECARD = auto()
    DATAMART = auto()


class VisualType(Enum):
    BAR_CHART = auto()
    LINE_CHART = auto()
    PIE_CHART = auto()
    TABLE = auto()
    MATRIX = auto()
    CARD = auto()
    MAP = auto()
    WATERFALL = auto()
    FUNNEL = auto()
    SCATTER = auto()
    TREEMAP = auto()
    GAUGE = auto()


class RefreshMode(Enum):
    IMPORT = auto()
    DIRECTQUERY = auto()
    COMPOSITE = auto()
    LIVE_CONNECTION = auto()
    STREAMING = auto()


class LayoutFormat(Enum):
    DESKTOP = auto()
    MOBILE = auto()
    PRINT_LAYOUT = auto()


@dataclass
class DatasetConfig:
    dataset_id: str
    dataset_name: str
    refresh_mode: RefreshMode
    row_count: int

    @property
    def is_import(self) -> bool:
        return self.refresh_mode == RefreshMode.IMPORT

    @property
    def is_directquery(self) -> bool:
        return self.refresh_mode == RefreshMode.DIRECTQUERY

    @property
    def is_composite(self) -> bool:
        return self.refresh_mode == RefreshMode.COMPOSITE

    @property
    def is_large_dataset(self) -> bool:
        return self.row_count >= 1_000_000

    @property
    def requires_gateway(self) -> bool:
        return self.refresh_mode in (RefreshMode.DIRECTQUERY, RefreshMode.LIVE_CONNECTION)


@dataclass
class PowerBIReport:
    report_id: str
    report_name: str
    report_type: ReportType
    layout: LayoutFormat
    _visuals: Dict[str, VisualType] = field(default_factory=dict)
    _dataset: Optional[DatasetConfig] = field(default=None)

    def add_visual(self, visual_id: str, visual_type: VisualType) -> None:
        if visual_id in self._visuals:
            raise ValueError(f"Visual {visual_id} already exists in report {self.report_id}")
        self._visuals[visual_id] = visual_type

    def get_visual(self, visual_id: str) -> Optional[VisualType]:
        return self._visuals.get(visual_id)

    @property
    def visuals(self) -> List[VisualType]:
        return list(self._visuals.values())

    @property
    def chart_visuals(self) -> List[VisualType]:
        chart_types = {VisualType.BAR_CHART, VisualType.LINE_CHART, VisualType.PIE_CHART,
                       VisualType.WATERFALL, VisualType.FUNNEL, VisualType.SCATTER,
                       VisualType.TREEMAP, VisualType.GAUGE}
        return [v for v in self.visuals if v in chart_types]

    @property
    def table_visuals(self) -> List[VisualType]:
        return [v for v in self.visuals if v in (VisualType.TABLE, VisualType.MATRIX)]

    @property
    def is_interactive(self) -> bool:
        return self.report_type == ReportType.INTERACTIVE

    @property
    def is_paginated(self) -> bool:
        return self.report_type == ReportType.PAGINATED

    @property
    def is_scorecard(self) -> bool:
        return self.report_type == ReportType.SCORECARD

    @property
    def visual_count(self) -> int:
        return len(self._visuals)

    def set_dataset(self, dataset_config: DatasetConfig) -> None:
        self._dataset = dataset_config

    @property
    def has_dataset(self) -> bool:
        return self._dataset is not None

    @property
    def requires_premium(self) -> bool:
        if self.is_paginated:
            return True
        if self.has_dataset and self._dataset.is_large_dataset:
            return True
        return False


@dataclass
class PowerBIWorkspace:
    workspace_id: str
    workspace_name: str
    _reports: Dict[str, PowerBIReport] = field(default_factory=dict)

    def add_report(self, report: PowerBIReport) -> None:
        if report.report_id in self._reports:
            raise ValueError(f"Report {report.report_id} already exists in workspace {self.workspace_id}")
        self._reports[report.report_id] = report

    def get_report(self, report_id: str) -> Optional[PowerBIReport]:
        return self._reports.get(report_id)

    @property
    def reports(self) -> List[PowerBIReport]:
        return list(self._reports.values())

    @property
    def interactive_reports(self) -> List[PowerBIReport]:
        return [r for r in self.reports if r.is_interactive]

    @property
    def paginated_reports(self) -> List[PowerBIReport]:
        return [r for r in self.reports if r.is_paginated]

    @property
    def premium_reports(self) -> List[PowerBIReport]:
        return [r for r in self.reports if r.requires_premium]

    @property
    def dataset_count(self) -> int:
        seen = set()
        for r in self.reports:
            if r.has_dataset:
                seen.add(r._dataset.dataset_id)
        return len(seen)

    def summary(self) -> dict:
        return {
            "workspace_id": self.workspace_id,
            "workspace_name": self.workspace_name,
            "total_reports": len(self._reports),
            "interactive_reports": len(self.interactive_reports),
            "paginated_reports": len(self.paginated_reports),
            "premium_reports": len(self.premium_reports),
            "dataset_count": self.dataset_count,
        }
