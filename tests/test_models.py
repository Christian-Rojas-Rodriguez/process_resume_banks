from datetime import date
from process_resume_banks.models import Transaction, Statement


def test_transaction_creation():
    t = Transaction(
        fecha=date(2025, 5, 18),
        comprobante="008423",
        referencia="SERVICIOS SAN JORGE",
        monto_pesos=20000.00,
        monto_dolares=0.00,
        tipo="consumo",
    )
    assert t.fecha == date(2025, 5, 18)
    assert t.comprobante == "008423"
    assert t.referencia == "SERVICIOS SAN JORGE"
    assert t.monto_pesos == 20000.00
    assert t.monto_dolares == 0.00
    assert t.tipo == "consumo"


def test_transaction_bonificacion():
    t = Transaction(
        fecha=date(2025, 5, 21),
        comprobante="",
        referencia="BONIFICACION PROMOCION",
        monto_pesos=-4000.00,
        monto_dolares=0.00,
        tipo="bonificacion",
    )
    assert t.monto_pesos == -4000.00
    assert t.tipo == "bonificacion"


def test_statement_creation():
    s = Statement(
        cierre=date(2025, 5, 29),
        vencimiento=date(2025, 6, 6),
        transactions=[],
    )
    assert s.cierre == date(2025, 5, 29)
    assert s.vencimiento == date(2025, 6, 6)
    assert s.transactions == []
