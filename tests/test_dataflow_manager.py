import pytest
from fabric.dataflow_manager import (
    DataflowType, RefreshSchedule, DataflowStatus, TransformStep,
    DataflowTransformation, FabricDataflow, DataflowOrchestrator
)


def test_transformation_creation():
    t = DataflowTransformation("s1", "Filter Active", TransformStep.FILTER_ROWS, "customers")
    assert t.step_id == "s1"
    assert t.source_table == "customers"

def test_transformation_is_merge():
    t = DataflowTransformation("s1", "Merge", TransformStep.MERGE_QUERIES, "orders")
    assert t.is_merge is True

def test_transformation_is_filter():
    t = DataflowTransformation("s1", "Filter", TransformStep.FILTER_ROWS, "orders")
    assert t.is_filter is True

def test_transformation_is_group_by():
    t = DataflowTransformation("s1", "Group", TransformStep.GROUP_BY, "orders")
    assert t.is_group_by is True

def test_transformation_is_add_column():
    t = DataflowTransformation("s1", "Add Col", TransformStep.ADD_COLUMN, "orders")
    assert t.is_add_column is True

def test_transformation_is_change_type():
    t = DataflowTransformation("s1", "Type", TransformStep.CHANGE_TYPE, "orders")
    assert t.is_change_type is True

def test_transformation_not_merge():
    t = DataflowTransformation("s1", "Filter", TransformStep.FILTER_ROWS, "orders")
    assert t.is_merge is False

def test_dataflow_creation():
    df = FabricDataflow("df1", "Sales Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    assert df.dataflow_id == "df1"
    assert df.workspace_id == "ws1"

def test_dataflow_add_transformation():
    df = FabricDataflow("df1", "Sales Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    t = DataflowTransformation("s1", "Filter", TransformStep.FILTER_ROWS, "orders")
    df.add_transformation(t)
    assert df.get_transformation("s1") is t

def test_dataflow_add_duplicate_transformation_raises():
    df = FabricDataflow("df1", "Sales Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    t = DataflowTransformation("s1", "Filter", TransformStep.FILTER_ROWS, "orders")
    df.add_transformation(t)
    with pytest.raises(ValueError):
        df.add_transformation(t)

def test_dataflow_transformation_count():
    df = FabricDataflow("df1", "Sales Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    df.add_transformation(DataflowTransformation("s1", "Filter", TransformStep.FILTER_ROWS, "orders"))
    df.add_transformation(DataflowTransformation("s2", "Group", TransformStep.GROUP_BY, "orders"))
    assert df.transformation_count == 2

def test_dataflow_merge_steps():
    df = FabricDataflow("df1", "Sales Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    df.add_transformation(DataflowTransformation("s1", "Merge", TransformStep.MERGE_QUERIES, "orders"))
    df.add_transformation(DataflowTransformation("s2", "Filter", TransformStep.FILTER_ROWS, "orders"))
    assert len(df.merge_steps) == 1

def test_dataflow_group_by_steps():
    df = FabricDataflow("df1", "Sales Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    df.add_transformation(DataflowTransformation("s1", "Group", TransformStep.GROUP_BY, "orders"))
    assert len(df.group_by_steps) == 1

def test_dataflow_is_gen2():
    df = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    assert df.is_gen2 is True

def test_dataflow_is_gen1():
    df = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN1, RefreshSchedule.WEEKLY, "ws1")
    assert df.is_gen1 is True

def test_dataflow_is_datamart():
    df = FabricDataflow("df1", "Mart", DataflowType.DATAMART, RefreshSchedule.ON_DEMAND, "ws1")
    assert df.is_datamart is True

def test_dataflow_mark_success():
    df = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    df.mark_success()
    assert df.is_succeeded is True
    assert df.is_failed is False

def test_dataflow_mark_failed():
    df = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    df.mark_failed("Connection timeout")
    assert df.is_failed is True
    assert df.is_succeeded is False

def test_dataflow_get_nonexistent_transformation():
    df = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    assert df.get_transformation("nonexistent") is None

def test_orchestrator_creation():
    o = DataflowOrchestrator("orch1")
    assert o.orchestrator_id == "orch1"

def test_orchestrator_register_dataflow():
    o = DataflowOrchestrator("orch1")
    df = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    o.register_dataflow(df)
    assert o.get_dataflow("df1") is df

def test_orchestrator_register_duplicate_raises():
    o = DataflowOrchestrator("orch1")
    df = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    o.register_dataflow(df)
    with pytest.raises(ValueError):
        o.register_dataflow(df)

def test_orchestrator_gen2_dataflows():
    o = DataflowOrchestrator("orch1")
    o.register_dataflow(FabricDataflow("df1", "Gen2", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1"))
    o.register_dataflow(FabricDataflow("df2", "Gen1", DataflowType.DATAFLOW_GEN1, RefreshSchedule.DAILY, "ws1"))
    assert len(o.gen2_dataflows) == 1

def test_orchestrator_successful_dataflows():
    o = DataflowOrchestrator("orch1")
    df1 = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    df1.mark_success()
    df2 = FabricDataflow("df2", "Flow2", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    o.register_dataflow(df1)
    o.register_dataflow(df2)
    assert len(o.successful_dataflows) == 1

def test_orchestrator_failed_dataflows():
    o = DataflowOrchestrator("orch1")
    df1 = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    df1.mark_failed("Error")
    o.register_dataflow(df1)
    assert len(o.failed_dataflows) == 1

def test_orchestrator_get_by_workspace():
    o = DataflowOrchestrator("orch1")
    o.register_dataflow(FabricDataflow("df1", "A", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1"))
    o.register_dataflow(FabricDataflow("df2", "B", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws2"))
    o.register_dataflow(FabricDataflow("df3", "C", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1"))
    result = o.get_by_workspace("ws1")
    assert len(result) == 2

def test_orchestrator_summary():
    o = DataflowOrchestrator("orch1")
    df1 = FabricDataflow("df1", "A", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    df1.mark_success()
    df2 = FabricDataflow("df2", "B", DataflowType.DATAFLOW_GEN1, RefreshSchedule.WEEKLY, "ws1")
    df2.mark_failed("Err")
    o.register_dataflow(df1)
    o.register_dataflow(df2)
    s = o.summary()
    assert s["total_dataflows"] == 2
    assert s["gen2_dataflows"] == 1
    assert s["successful_dataflows"] == 1
    assert s["failed_dataflows"] == 1

def test_orchestrator_get_nonexistent():
    o = DataflowOrchestrator("orch1")
    assert o.get_dataflow("nonexistent") is None

def test_dataflow_default_status_configured():
    df = FabricDataflow("df1", "Flow", DataflowType.DATAFLOW_GEN2, RefreshSchedule.DAILY, "ws1")
    assert df.is_succeeded is False
    assert df.is_failed is False

def test_orchestrator_empty_dataflows():
    o = DataflowOrchestrator("orch1")
    assert o.dataflows == []
