"""app/database/model_repository.py — Local Model Registry & Hardware Allocation Repository."""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from .connection import Database


class ModelRepository:
    """Tracks local model weights, parameter footprints, and VRAM utilization."""

    def __init__(self, db: Database):
        self.db = db

    def list_models(self) -> List[Dict[str, Any]]:
        cursor = self.db.execute("SELECT * FROM models ORDER BY vram_required_gb ASC")
        return [dict(row) for row in cursor.fetchall()]

    def get_model(self, name: str) -> Optional[Dict[str, Any]]:
        cursor = self.db.execute("SELECT * FROM models WHERE name = ? OR id = ?", (name, name))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_model_status(self, name: str, status: str) -> bool:
        with self.db._conn:
            cursor = self.db.execute("UPDATE models SET status = ? WHERE name = ?", (status, name))
            return cursor.rowcount > 0

    def get_hardware_telemetry(self) -> Dict[str, Any]:
        """Simulate hardware sensor readings: GPU VRAM, AVX-512 vector status, and temperature."""
        models = self.list_models()
        allocated_vram = sum(m["vram_required_gb"] for m in models if m["status"] == "READY")
        total_vram_gb = 48.0  # NVIDIA RTX 6000 Ada / A6000 appliance spec

        return {
            "appliance_tier": "SOVEREIGN_ONPREM_AIRGAP",
            "gpu_hardware": "NVIDIA RTX 6000 Ada Generation (48GB GDDR6 with ECC)",
            "total_vram_gb": total_vram_gb,
            "allocated_vram_gb": round(allocated_vram, 2),
            "free_vram_gb": round(total_vram_gb - allocated_vram, 2),
            "vram_utilization_percent": round((allocated_vram / total_vram_gb) * 100, 1),
            "cpu_instruction_sets": ["AVX-512", "AMX", "VNNI", "FMA3"],
            "gpu_temp_celsius": 48.5,
            "airgap_physical_status": "DISCONNECTED_ZERO_EGRESS",
        }
