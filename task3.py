from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
VENV_LIB_DIR = PROJECT_ROOT / "venv" / "lib"
VENV_SITE_PACKAGES = sorted(VENV_LIB_DIR.glob("python*/site-packages"))
if VENV_SITE_PACKAGES:
	venv_site_packages_path = str(VENV_SITE_PACKAGES[0])
	if venv_site_packages_path not in sys.path:
		sys.path.insert(0, venv_site_packages_path)

import dash
import pandas as pd
import plotly.express as px
from dash import dcc, html


DATA_DIR = Path("data")
FORMATTED_DATA_FILE = Path("formatted_output.csv")


def load_sales_data() -> pd.DataFrame:
	if FORMATTED_DATA_FILE.exists():
		df = pd.read_csv(FORMATTED_DATA_FILE)
	else:
		files = sorted(DATA_DIR.glob("daily_sales_data_*.csv"))
		df = pd.concat((pd.read_csv(file_path) for file_path in files), ignore_index=True)
		df = df[df["product"].str.strip().str.lower() == "pink morsel"].copy()
		df["price"] = df["price"].str.replace("$", "", regex=False).astype(float)
		df["Sales"] = df["quantity"] * df["price"]
		df = df[["Sales", "date", "region"]].rename(
			columns={"date": "Date", "region": "Region"}
		)

	df["Date"] = pd.to_datetime(df["Date"])
	df["Sales"] = pd.to_numeric(df["Sales"])

	# Aggregate daily totals so the trend clearly shows the pre/post price-change period.
	daily_sales = (
		df.groupby("Date", as_index=False)["Sales"]
		.sum()
		.sort_values("Date")
	)
	return daily_sales


def create_app() -> dash.Dash:
	app = dash.Dash(__name__)
	daily_sales = load_sales_data()

	fig = px.line(
		daily_sales,
		x="Date",
		y="Sales",
		title="Pink Morsel Daily Sales Over Time",
		labels={"Date": "Date", "Sales": "Sales (USD)"},
	)
	fig.update_traces(mode="lines")

	app.layout = html.Div(
		[
			html.H1("Soul Foods Pink Morsel Sales Visualiser"),
			dcc.Graph(figure=fig),
		],
		style={"maxWidth": "1000px", "margin": "0 auto", "padding": "1.5rem"},
	)
	return app


app = create_app()


if __name__ == "__main__":
	app.run(debug=True)
