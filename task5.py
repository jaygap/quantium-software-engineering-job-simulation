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
from dash import Input, Output, dcc, html


DATA_DIR = PROJECT_ROOT / "data"
FORMATTED_DATA_FILE = PROJECT_ROOT / "formatted_output.csv"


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
	df["Region"] = df["Region"].str.strip().str.lower()
	return df


def build_sales_figure(df: pd.DataFrame, selected_region: str) -> px.line:
	filtered_df = df if selected_region == "all" else df[df["Region"] == selected_region]

	daily_sales = (
		filtered_df.groupby("Date", as_index=False)["Sales"].sum().sort_values("Date")
	)

	region_label = "All Regions" if selected_region == "all" else selected_region.title()
	fig = px.line(
		daily_sales,
		x="Date",
		y="Sales",
		title=f"Pink Morsel Daily Sales: {region_label}",
		labels={"Date": "Date", "Sales": "Sales (USD)"},
	)
	fig.update_traces(mode="lines", line={"width": 3, "color": "#b13a00"})
	price_increase_date = pd.Timestamp("2021-01-15")
	fig.add_shape(
		type="line",
		x0=price_increase_date,
		x1=price_increase_date,
		y0=0,
		y1=1,
		xref="x",
		yref="paper",
		line={"width": 2, "dash": "dash", "color": "#083d77"},
	)
	fig.add_annotation(
		x=price_increase_date,
		y=1,
		xref="x",
		yref="paper",
		text="Price increase (2021-01-15)",
		showarrow=False,
		xanchor="left",
		yanchor="bottom",
		font={"color": "#083d77", "size": 12},
	)
	fig.update_layout(
		plot_bgcolor="#fff8ed",
		paper_bgcolor="#fff8ed",
		font={"family": "Georgia, Times New Roman, serif", "color": "#1f2a44"},
	)
	return fig


def create_app() -> dash.Dash:
	app = dash.Dash(__name__)
	sales_df = load_sales_data()

	app.layout = html.Div(
		[
			html.H1("Soul Foods Pink Morsel Sales Visualiser", className="app-title"),
			html.P(
				"Explore how daily sales changed before and after the January 15, 2021 price increase.",
				className="app-subtitle",
			),
			html.Div(
				[
					html.Label("Filter by region", className="control-label"),
					dcc.RadioItems(
						id="region-filter",
						options=[
							{"label": "north", "value": "north"},
							{"label": "east", "value": "east"},
							{"label": "south", "value": "south"},
							{"label": "west", "value": "west"},
							{"label": "all", "value": "all"},
						],
						value="all",
						className="radio-group",
						inline=True,
					),
				],
				className="control-panel",
			),
			dcc.Graph(id="sales-line-chart", figure=build_sales_figure(sales_df, "all")),
		],
		className="app-shell",
	)

	@app.callback(
		Output("sales-line-chart", "figure"),
		Input("region-filter", "value"),
	)
	def update_chart(selected_region: str):
		return build_sales_figure(sales_df, selected_region)

	return app


app = create_app()


if __name__ == "__main__":
	app.run(debug=True)
