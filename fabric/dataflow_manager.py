from enum import Enum, auto
from dataclasses import dataclass, field
from typing import List, Optional, Dict


class DataflowType(Enum):
    DATAFLOW_GEN1 = auto()
    DATAFLOW_GEN2 = auto()
    DATAMART = auto()


class RefreshSchedule(Enum):
    HOURLY = auto()
    DAILY = auto()
    WEEKLY = auto()
    ON_DEMAND = auto()


class DataflowStatus(Enum):
    CONFIGURED = auto()
    REFRESHING = auto()
    SUCCEEDED = auto()
    FAILED = auto()
    DISABLED = auto()


class TransformStep(Enum):
    GET_DATA = auto()
    FILTER_ROWS = auto()
    CHOOSE_COLUMNS = auto()
    GROUP_BY = auto()
    MERGE_QUERIES = auto()
    APPEND_QUERIES = auto()
    ADD_COLUMN = auto()
    CHANGE_TYPE = auto()


@dataclass
class DataflowTransformation:
    step_id: str
    step_name: str
    step_type: TransformStep
    source_table: str

    @property
    def is_merge(self) -> bool:
        return self.step_type == TransformStep.MERGE_QUERIES

    @property
    def is_filter(self) -> bool:
        return self.step_type == TransformStep.FILTER_ROWS

    @property
    def is_group_by(self) -> bool:
        return self.step_type == TransformStep.GROUP_BY

    @property
    def is_add_column(self) -> bool:
        return self.step_type == TransformStep.ADD_COLUMN

    @property
    def is_change_type(self) -> bool:
        return self.step_type == TransformStep.CHANGE_TYPE


@dataclass
class FabricDataflow:
    dataflow_id: str
    dataflow_name: str
    dataflow_type: DataflowType
    schedule: RefreshSchedule
    workspace_id: str
    _transformations: Dict[str, DataflowTransformation] = field(default_factory=dict)
    _status: DataflowStatus = field(default=DataflowStatus.CONFIGURED)
    _error_msg: Optional[str] = field(default=None)

    def add_transformation(self, step: DataflowTransformation) -> None:
        if step.step_id in self._transformations:
            raise ValueError(f"Step {step.step_id} already exists in dataflow {self.dataflow_id}")
        self._transformations[step.step_id] = step

    def get_transformation(self, step_id: str) -> Optional[DataflowTransformation]:
        return self._transformations.get(step_id)

    @property
    def transformations(self) -> List[DataflowTransformation]:
        return list(self._transformations.values())

    @property
    def merge_steps(self) -> List[DataflowTransformation]:
        return [s for s in self.transformations if s.is_merge]

    @property
    def group_by_steps(self) -> List[DataflowTransformation]:
        return [s for s in self.transformations if s.is_group_by]

    @property
    def is_gen2(self) -> bool:
        return self.dataflow_type == DataflowType.DATAFLOW_GEN2

    @property
    def is_gen1(self) -> bool:
        return self.dataflow_type == DataflowType.DATAFLOW_GEN1

    @property
    def is_datamart(self) -> bool:
        return self.dataflow_type == DataflowType.DATAMART

    def mark_success(self) -> None:
        self._status = DataflowStatus.SUCCEEDED
        self._error_msg = None

    def mark_failed(self, error_msg: str) -> None:
        self._status = DataflowStatus.FAILED
        self._error_msg = error_msg

    @property
    def is_succeeded(self) -> bool:
        return self._status == DataflowStatus.SUCCEEDED

    @property
    def is_failed(self) -> bool:
        return self._status == DataflowStatus.FAILED

    @property
    def transformation_count(self) -> int:
        return len(self._transformations)


@dataclass
class DataflowOrchestrator:
    orchestrator_id: str
    _dataflows: Dict[str, FabricDataflow] = field(default_factory=dict)

    def register_dataflow(self, dataflow: FabricDataflow) -> None:
        if dataflow.dataflow_id in self._dataflows:
            raise ValueError(f"Dataflow {dataflow.dataflow_id} already registered")
        self._dataflows[dataflow.dataflow_id] = dataflow

    def get_dataflow(self, dataflow_id: str) -> Optional[FabricDataflow]:
        return self._dataflows.get(dataflow_id)

    @property
    def dataflows(self) -> List[FabricDataflow]:
        return list(self._dataflows.values())

    @property
    def gen2_dataflows(self) -> List[FabricDataflow]:
        return [d for d in self.dataflows if d.is_gen2]

    @property
    def successful_dataflows(self) -> List[FabricDataflow]:
        return [d for d in self.dataflows if d.is_succeeded]

    @property
    def failed_dataflows(self) -> List[FabricDataflow]:
        return [d for d in self.dataflows if d.is_failed]

    def get_by_workspace(self, workspace_id: str) -> List[FabricDataflow]:
        return [d for d in self.dataflows if d.workspace_id == workspace_id]

    def summary(self) -> dict:
        return {
            "orchestrator_id": self.orchestrator_id,
            "total_dataflows": len(self._dataflows),
            "gen2_dataflows": len(self.gen2_dataflows),
            "successful_dataflows": len(self.successful_dataflows),
            "failed_dataflows": len(self.failed_dataflows),
        }
