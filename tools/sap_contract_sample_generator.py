#!/usr/bin/env python3
"""Generate SAP purchase contract entry samples from structured input.

This helper focuses on common MM purchasing contract fields for transaction
ME31K and produces a human-readable Markdown guide that users can follow.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class ContractItem:
    line_no: int
    material_code: str
    description: str
    quantity: float
    unit: str
    net_price: float
    currency: str
    plant: Optional[str] = None
    storage_location: Optional[str] = None
    tax_code: Optional[str] = None


@dataclass
class PurchaseContractRequest:
    company_code: str
    purchasing_org: str
    purchasing_group: str
    vendor: str
    contract_type: str
    validity_start: str
    validity_end: str
    payment_terms: Optional[str] = None
    incoterms: Optional[str] = None
    header_text: Optional[str] = None
    items: List[ContractItem] = field(default_factory=list)


REQUIRED_KEYS = {
    "company_code",
    "purchasing_org",
    "purchasing_group",
    "vendor",
    "contract_type",
    "validity_start",
    "validity_end",
    "items",
}


class InputValidationError(ValueError):
    """Raised when a request payload does not match required structure."""


def _require_keys(payload: Dict[str, Any]) -> None:
    missing = sorted(REQUIRED_KEYS - payload.keys())
    if missing:
        raise InputValidationError(
            f"Missing required top-level fields: {', '.join(missing)}"
        )


def _parse_item(raw_item: Dict[str, Any], index: int) -> ContractItem:
    required_item_keys = {
        "material_code",
        "description",
        "quantity",
        "unit",
        "net_price",
        "currency",
    }
    missing = sorted(required_item_keys - raw_item.keys())
    if missing:
        raise InputValidationError(
            f"Item {index} is missing fields: {', '.join(missing)}"
        )

    return ContractItem(
        line_no=index,
        material_code=str(raw_item["material_code"]),
        description=str(raw_item["description"]),
        quantity=float(raw_item["quantity"]),
        unit=str(raw_item["unit"]),
        net_price=float(raw_item["net_price"]),
        currency=str(raw_item["currency"]),
        plant=(str(raw_item["plant"]) if raw_item.get("plant") else None),
        storage_location=(
            str(raw_item["storage_location"]) if raw_item.get("storage_location") else None
        ),
        tax_code=(str(raw_item["tax_code"]) if raw_item.get("tax_code") else None),
    )


def parse_request(payload: Dict[str, Any]) -> PurchaseContractRequest:
    _require_keys(payload)

    raw_items = payload.get("items")
    if not isinstance(raw_items, list) or len(raw_items) == 0:
        raise InputValidationError("items must be a non-empty array")

    items = [_parse_item(raw_item, i + 1) for i, raw_item in enumerate(raw_items)]

    return PurchaseContractRequest(
        company_code=str(payload["company_code"]),
        purchasing_org=str(payload["purchasing_org"]),
        purchasing_group=str(payload["purchasing_group"]),
        vendor=str(payload["vendor"]),
        contract_type=str(payload["contract_type"]),
        validity_start=str(payload["validity_start"]),
        validity_end=str(payload["validity_end"]),
        payment_terms=(str(payload["payment_terms"]) if payload.get("payment_terms") else None),
        incoterms=(str(payload["incoterms"]) if payload.get("incoterms") else None),
        header_text=(str(payload["header_text"]) if payload.get("header_text") else None),
        items=items,
    )


def build_markdown_guide(request: PurchaseContractRequest) -> str:
    lines: List[str] = []
    lines.append("# SAP 구매계약 입력 샘플 (ME31K)")
    lines.append("")
    lines.append("## 1) 사전 준비")
    lines.append("- 트랜잭션 코드: `ME31K`")
    lines.append("- 문서유형(Contract Type), 거래처(Vendor), 구매조직/구매그룹이 사전에 유효한지 확인")
    lines.append("")

    lines.append("## 2) Header 화면 입력")
    lines.append("| SAP 필드 | 입력 값 |")
    lines.append("|---|---|")
    lines.append(f"| Company Code | `{request.company_code}` |")
    lines.append(f"| Purchasing Organization | `{request.purchasing_org}` |")
    lines.append(f"| Purchasing Group | `{request.purchasing_group}` |")
    lines.append(f"| Vendor | `{request.vendor}` |")
    lines.append(f"| Contract Type | `{request.contract_type}` |")
    lines.append(f"| Validity Start | `{request.validity_start}` |")
    lines.append(f"| Validity End | `{request.validity_end}` |")
    if request.payment_terms:
        lines.append(f"| Payment Terms | `{request.payment_terms}` |")
    if request.incoterms:
        lines.append(f"| Incoterms | `{request.incoterms}` |")
    if request.header_text:
        lines.append(f"| Header Text | `{request.header_text}` |")
    lines.append("")

    lines.append("## 3) Item Overview 입력")
    lines.append(
        "| Line | Material | Description | Qty | UoM | Net Price | Plant | SLoc | Tax Code |"
    )
    lines.append("|---:|---|---|---:|---|---:|---|---|---|")
    for item in request.items:
        lines.append(
            "| {line} | `{material}` | {desc} | {qty:.2f} | {unit} | {price:.2f} {cur} | {plant} | {sloc} | {tax} |".format(
                line=item.line_no,
                material=item.material_code,
                desc=item.description,
                qty=item.quantity,
                unit=item.unit,
                price=item.net_price,
                cur=item.currency,
                plant=item.plant or "-",
                sloc=item.storage_location or "-",
                tax=item.tax_code or "-",
            )
        )

    lines.append("")
    lines.append("## 4) 저장 전 체크리스트")
    lines.append("- [ ] 유효기간이 계약 정책에 맞는지 확인")
    lines.append("- [ ] 가격단위/통화가 견적서와 일치하는지 확인")
    lines.append("- [ ] 세금코드 및 계정지정(필요 시) 확인")
    lines.append("- [ ] 저장 후 생성된 계약번호를 요청자에게 공유")

    return "\n".join(lines)


def load_json(path: Path) -> Dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise InputValidationError(f"Invalid JSON: {exc}") from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate SAP ME31K entry sample from request JSON"
    )
    parser.add_argument("--input", required=True, help="Path to input JSON file")
    parser.add_argument(
        "--output",
        help="Optional output Markdown path. If omitted, print to stdout.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    payload = load_json(Path(args.input))
    request = parse_request(payload)
    guide = build_markdown_guide(request)

    if args.output:
        Path(args.output).write_text(guide + "\n", encoding="utf-8")
    else:
        print(guide)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
