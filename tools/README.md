# SAP 구매계약 입력 샘플 생성기

사용자가 구매계약 요청 정보를 입력하면, SAP `ME31K` 화면에 어떻게 입력하면 되는지
마크다운 가이드 형태로 자동 생성해 주는 간단한 스크립트입니다.

## 사용 방법

```bash
python3 tools/sap_contract_sample_generator.py \
  --input tools/sap_contract_sample_input.json \
  --output /tmp/me31k-sample.md
```

`--output`을 생략하면 표준출력으로 가이드가 출력됩니다.

## 입력 포맷

입력은 JSON 파일이며 아래 필드는 필수입니다.

- `company_code`
- `purchasing_org`
- `purchasing_group`
- `vendor`
- `contract_type`
- `validity_start`
- `validity_end`
- `items` (1개 이상)

각 item은 아래 필드가 필수입니다.

- `material_code`
- `description`
- `quantity`
- `unit`
- `net_price`
- `currency`

옵션 필드로 `plant`, `storage_location`, `tax_code`, `payment_terms`, `incoterms`,
`header_text`를 넣을 수 있습니다.
