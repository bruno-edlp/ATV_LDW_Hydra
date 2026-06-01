from pydantic import BaseModel, Field, model_validator
from datetime import date
from typing import Optional


class WaterIntakeCreate(BaseModel):
    amount_ml: int = Field(..., gt=0, le=5000, description="Quantidade de água em ml (1 a 5000)")
    date: Optional[str] = Field(None, description="Data no formato YYYY-MM-DD (padrão: hoje)")
    note: Optional[str] = Field(None, max_length=200, description="Observação opcional")

    @model_validator(mode="after")
    def fill_date(self):
        if not self.date:
            self.date = str(date.today())
        else:
            try:
                date.fromisoformat(self.date)
            except ValueError:
                raise ValueError("Data inválida. Use o formato YYYY-MM-DD.")
        return self


class GoalUpdate(BaseModel):
    goal_ml: int = Field(..., ge=500, le=10000, description="Meta diária de água em ml (500 a 10000)")