from pydantic import BaseModel, RootModel
from typing import List, Dict, Any

class Refurbishment_measures(BaseModel):
    measure_name: str
    measure_cost: float

class Funding_request(BaseModel):
    measures: dict


class Chat_request(BaseModel):
    request: str
    model: int = 0
    temperature: float = 0

class BuildingFile(RootModel[Dict[str, Any]]):
    pass

class FundingProgram(BaseModel):
    program: str
    measures: List[Any]

class StructuredOutput(BaseModel):
    funding_programs: List[FundingProgram] = []

class AIResponse(BaseModel):
    structured_output: StructuredOutput
    summary: str

