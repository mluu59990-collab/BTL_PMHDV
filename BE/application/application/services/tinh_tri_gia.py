"""Ước tính trị giá từ tham số người dùng cung cấp, không tra bảng thuế pháp lý."""

from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal, localcontext

from application.domain.ngoai_le import UseCaseError

CENT = Decimal("0.01")
ZERO = Decimal("0.00")
MONEY_LIMIT = Decimal("9999999999999999.99")


def round_money(amount):
    rounded = Decimal(amount).quantize(CENT, rounding=ROUND_HALF_UP)
    if rounded > MONEY_LIMIT:
        raise UseCaseError(422, "Số tiền vượt phạm vi hỗ trợ")
    return rounded


def _allocate_usd(amount, weights):
    total = sum(weights)
    result = [
        (amount * weight / total).quantize(CENT, rounding=ROUND_DOWN) for weight in weights[:-1]
    ]
    remaining = amount - sum(result)
    return [*result, remaining]


def estimate(value, lcc):
    with localcontext() as context:
        context.prec = 64
        goods = [line.unit_value_usd * line.quantity for line in value.items]
        weights = goods if sum(goods) else [Decimal(line.quantity) for line in value.items]
        allocation = _allocate_usd(value.freight_usd + value.insurance_usd, weights)
        items = []
        for line, price, extra in zip(value.items, goods, allocation, strict=True):
            customs = round_money((price + extra) * value.usd_to_vnd)
            duty = round_money(customs * line.import_duty_pct / 100)
            vat = round_money((customs + duty) * line.vat_pct / 100)
            items.append(
                {
                    "name": line.name,
                    "goods_usd": price,
                    "allocated_freight_insurance_usd": extra,
                    "customs_value_vnd": customs,
                    "import_duty_vnd": duty,
                    "vat_vnd": vat,
                }
            )
        totals = {
            key: round_money(sum(line[key] for line in items))
            for key in (
                "customs_value_vnd",
                "import_duty_vnd",
                "vat_vnd",
            )
        }
        totals["tax_vnd"] = round_money(totals["import_duty_vnd"] + totals["vat_vnd"])
        totals["lcc_vnd"] = round_money(lcc)
        totals["tax_plus_lcc_vnd"] = round_money(totals["tax_vnd"] + lcc)
        totals["goods_usd"] = round_money(sum(goods))
        return {
            "estimated": True,
            "items": [
                {
                    key: f"{amount:.2f}" if isinstance(amount, Decimal) else amount
                    for key, amount in line.items()
                }
                for line in items
            ],
            "totals": {key: f"{amount:.2f}" for key, amount in totals.items()},
        }


def invoice_totals(items):
    subtotal = [round_money(line.unit_price_vnd * line.quantity) for line in items]
    tax = [
        round_money(base * line.vat_pct / 100) for line, base in zip(items, subtotal, strict=True)
    ]
    return {
        "subtotal_vnd": f"{round_money(sum(subtotal)):.2f}",
        "vat_vnd": f"{round_money(sum(tax)):.2f}",
        "total_vnd": f"{round_money(sum(subtotal) + sum(tax)):.2f}",
    }
