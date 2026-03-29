import pytest
from powerbi.report_manager import (
    ReportType, VisualType, RefreshMode, LayoutFormat,
    DatasetConfig, PowerBIReport, PowerBIWorkspace
)


def test_dataset_config_creation():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.IMPORT, 500_000)
    assert ds.dataset_id == "ds1"
    assert ds.dataset_name == "Sales"

def test_dataset_is_import():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.IMPORT, 100)
    assert ds.is_import is True

def test_dataset_is_directquery():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.DIRECTQUERY, 100)
    assert ds.is_directquery is True

def test_dataset_is_composite():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.COMPOSITE, 100)
    assert ds.is_composite is True

def test_dataset_is_large_dataset_true():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.IMPORT, 1_000_000)
    assert ds.is_large_dataset is True

def test_dataset_is_large_dataset_false():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.IMPORT, 999_999)
    assert ds.is_large_dataset is False

def test_dataset_requires_gateway_directquery():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.DIRECTQUERY, 100)
    assert ds.requires_gateway is True

def test_dataset_requires_gateway_live_connection():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.LIVE_CONNECTION, 100)
    assert ds.requires_gateway is True

def test_dataset_requires_gateway_import_false():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.IMPORT, 100)
    assert ds.requires_gateway is False

def test_dataset_requires_gateway_composite_false():
    ds = DatasetConfig("ds1", "Sales", RefreshMode.COMPOSITE, 100)
    assert ds.requires_gateway is False

def test_report_creation():
    r = PowerBIReport("r1", "Sales Dashboard", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    assert r.report_id == "r1"
    assert r.report_name == "Sales Dashboard"

def test_report_add_visual():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    r.add_visual("v1", VisualType.BAR_CHART)
    assert r.get_visual("v1") == VisualType.BAR_CHART

def test_report_add_duplicate_visual_raises():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    r.add_visual("v1", VisualType.BAR_CHART)
    with pytest.raises(ValueError):
        r.add_visual("v1", VisualType.LINE_CHART)

def test_report_visual_count():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    r.add_visual("v1", VisualType.BAR_CHART)
    r.add_visual("v2", VisualType.TABLE)
    assert r.visual_count == 2

def test_report_chart_visuals():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    r.add_visual("v1", VisualType.BAR_CHART)
    r.add_visual("v2", VisualType.TABLE)
    r.add_visual("v3", VisualType.LINE_CHART)
    assert len(r.chart_visuals) == 2

def test_report_table_visuals():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    r.add_visual("v1", VisualType.TABLE)
    r.add_visual("v2", VisualType.MATRIX)
    r.add_visual("v3", VisualType.BAR_CHART)
    assert len(r.table_visuals) == 2

def test_report_is_interactive():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    assert r.is_interactive is True

def test_report_is_paginated():
    r = PowerBIReport("r1", "Invoice", ReportType.PAGINATED, LayoutFormat.PRINT_LAYOUT)
    assert r.is_paginated is True

def test_report_is_scorecard():
    r = PowerBIReport("r1", "Scorecard", ReportType.SCORECARD, LayoutFormat.DESKTOP)
    assert r.is_scorecard is True

def test_report_set_dataset():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    ds = DatasetConfig("ds1", "Sales", RefreshMode.IMPORT, 100)
    r.set_dataset(ds)
    assert r.has_dataset is True

def test_report_no_dataset():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    assert r.has_dataset is False

def test_report_requires_premium_paginated():
    r = PowerBIReport("r1", "Invoice", ReportType.PAGINATED, LayoutFormat.PRINT_LAYOUT)
    assert r.requires_premium is True

def test_report_requires_premium_large_dataset():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    ds = DatasetConfig("ds1", "BigData", RefreshMode.IMPORT, 2_000_000)
    r.set_dataset(ds)
    assert r.requires_premium is True

def test_report_not_requires_premium_small_dataset():
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    ds = DatasetConfig("ds1", "Small", RefreshMode.IMPORT, 100)
    r.set_dataset(ds)
    assert r.requires_premium is False

def test_workspace_creation():
    w = PowerBIWorkspace("ws1", "Analytics Workspace")
    assert w.workspace_id == "ws1"
    assert w.workspace_name == "Analytics Workspace"

def test_workspace_add_report():
    w = PowerBIWorkspace("ws1", "Analytics")
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    w.add_report(r)
    assert w.get_report("r1") is r

def test_workspace_add_duplicate_report_raises():
    w = PowerBIWorkspace("ws1", "Analytics")
    r = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    w.add_report(r)
    with pytest.raises(ValueError):
        w.add_report(r)

def test_workspace_interactive_reports():
    w = PowerBIWorkspace("ws1", "Analytics")
    w.add_report(PowerBIReport("r1", "Interactive", ReportType.INTERACTIVE, LayoutFormat.DESKTOP))
    w.add_report(PowerBIReport("r2", "Paginated", ReportType.PAGINATED, LayoutFormat.PRINT_LAYOUT))
    assert len(w.interactive_reports) == 1

def test_workspace_paginated_reports():
    w = PowerBIWorkspace("ws1", "Analytics")
    w.add_report(PowerBIReport("r1", "Interactive", ReportType.INTERACTIVE, LayoutFormat.DESKTOP))
    w.add_report(PowerBIReport("r2", "Paginated", ReportType.PAGINATED, LayoutFormat.PRINT_LAYOUT))
    assert len(w.paginated_reports) == 1

def test_workspace_premium_reports():
    w = PowerBIWorkspace("ws1", "Analytics")
    w.add_report(PowerBIReport("r1", "Pag", ReportType.PAGINATED, LayoutFormat.PRINT_LAYOUT))
    r2 = PowerBIReport("r2", "Interac", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    w.add_report(r2)
    assert len(w.premium_reports) == 1

def test_workspace_dataset_count():
    w = PowerBIWorkspace("ws1", "Analytics")
    ds1 = DatasetConfig("ds1", "Sales", RefreshMode.IMPORT, 100)
    ds2 = DatasetConfig("ds2", "HR", RefreshMode.IMPORT, 200)
    r1 = PowerBIReport("r1", "Sales", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    r1.set_dataset(ds1)
    r2 = PowerBIReport("r2", "Finance", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    r2.set_dataset(ds1)
    r3 = PowerBIReport("r3", "HR", ReportType.INTERACTIVE, LayoutFormat.DESKTOP)
    r3.set_dataset(ds2)
    w.add_report(r1)
    w.add_report(r2)
    w.add_report(r3)
    assert w.dataset_count == 2

def test_workspace_summary():
    w = PowerBIWorkspace("ws1", "Analytics")
    w.add_report(PowerBIReport("r1", "i1", ReportType.INTERACTIVE, LayoutFormat.DESKTOP))
    w.add_report(PowerBIReport("r2", "p1", ReportType.PAGINATED, LayoutFormat.PRINT_LAYOUT))
    s = w.summary()
    assert s["total_reports"] == 2
    assert s["interactive_reports"] == 1

def test_workspace_get_nonexistent_report():
    w = PowerBIWorkspace("ws1", "Analytics")
    assert w.get_report("nonexistent") is None
