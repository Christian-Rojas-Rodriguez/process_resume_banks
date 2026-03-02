"""Data models for credit card statement data."""

from dataclasses import dataclass
from datetime import date


@dataclass
class Transaction:
    """A single credit card transaction."""

    fecha: date
    comprobante: str
    referencia: str
    monto_pesos: float
    monto_dolares: float
    tipo: str  # "consumo" or "bonificacion"


@dataclass
class Statement:
    """A parsed credit card statement."""

    cierre: date
    vencimiento: date
    transactions: list[Transaction]
