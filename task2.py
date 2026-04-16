from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path


DATA_DIR = Path("data")
OUTPUT_FILE = Path("formatted_output.csv")


def parse_price(price_text: str) -> Decimal:
	cleaned = price_text.strip().replace("$", "").replace(",", "")
	try:
		return Decimal(cleaned)
	except InvalidOperation as exc:
		raise ValueError(f"Invalid price value: {price_text!r}") from exc


def is_pink_morsel(product: str) -> bool:
	normalized = product.strip().lower()
	return normalized == "pink morsel" or normalized == "pink morsels"


def build_output_rows() -> list[dict[str, str]]:
	output_rows: list[dict[str, str]] = []

	input_files = sorted(DATA_DIR.glob("daily_sales_data_*.csv"))
	for file_path in input_files:
		with file_path.open("r", newline="", encoding="utf-8") as csv_file:
			reader = csv.DictReader(csv_file)
			for row in reader:
				if not is_pink_morsel(row.get("product", "")):
					continue

				quantity = Decimal(row["quantity"])
				price = parse_price(row["price"])
				sales = quantity * price

				output_rows.append(
					{
						"Sales": f"{sales:.2f}",
						"Date": row["date"],
						"Region": row["region"],
					}
				)

	return output_rows


def write_output(rows: list[dict[str, str]]) -> None:
	with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as csv_file:
		writer = csv.DictWriter(csv_file, fieldnames=["Sales", "Date", "Region"])
		writer.writeheader()
		writer.writerows(rows)


def main() -> None:
	rows = build_output_rows()
	write_output(rows)


if __name__ == "__main__":
	main()
