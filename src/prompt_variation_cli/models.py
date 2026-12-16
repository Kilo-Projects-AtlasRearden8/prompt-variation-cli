"""Data models for prompt variation runs."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Variation:
    index: int
    text: str
    output: str | None = None

    def to_dict(self) -> dict:
        return {"index": self.index, "text": self.text, "output": self.output}

    @staticmethod
    def from_dict(data: dict) -> "Variation":
        return Variation(index=int(data["index"]), text=str(data["text"]), output=data.get("output"))


@dataclass
class RunRecord:
    run_id: str
    created_at: str
    command: str
    endpoint: str
    model: str
    temperature: float
    base_prompt: str
    count: int
    variations: list[Variation] = field(default_factory=list)

    @classmethod
    def create(
        cls,
        command: str,
        endpoint: str,
        model: str,
        temperature: float,
        base_prompt: str,
        count: int,
    ) -> "RunRecord":
        now = datetime.now(timezone.utc)
        return cls(
            run_id=now.strftime("%Y%m%dT%H%M%SZ"),
            created_at=now.isoformat(),
            command=command,
            endpoint=endpoint,
            model=model,
            temperature=temperature,
            base_prompt=base_prompt,
            count=count,
        )

    def add_variation(self, index: int, text: str, output: str | None = None) -> None:
        self.variations.append(Variation(index=index, text=text, output=output))

    def to_dict(self) -> dict:
        return {
            "run_id": self.run_id,
            "created_at": self.created_at,
            "command": self.command,
            "endpoint": self.endpoint,
            "model": self.model,
            "temperature": self.temperature,
            "base_prompt": self.base_prompt,
            "count": self.count,
            "variations": [variation.to_dict() for variation in self.variations],
        }

    @staticmethod
    def from_dict(data: dict) -> "RunRecord":
        record = RunRecord(
            run_id=str(data["run_id"]),
            created_at=str(data["created_at"]),
            command=str(data["command"]),
            endpoint=str(data["endpoint"]),
            model=str(data["model"]),
            temperature=float(data["temperature"]),
            base_prompt=str(data["base_prompt"]),
            count=int(data["count"]),
        )
        for item in data.get("variations", []):
            record.add_variation(
                index=int(item["index"]),
                text=str(item["text"]),
                output=item.get("output"),
            )
        return record
