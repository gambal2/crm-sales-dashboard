"""Interactive CRM sales dashboard (Dash).

Run with:  python crm_sales_dashboard.py   then open http://127.0.0.1:8050
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

FOLDER = Path(__file__).parent
ALL = "All"

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
GOOD, BAD = "#006c10", "#c22f30"
FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"


def load_deals():
    """Closed deals (won or lost) with the agent's manager, office and closing quarter."""
    pipeline = pd.read_csv(FOLDER / "sales_pipeline.csv", parse_dates=["engage_date", "close_date"])
    teams = pd.read_csv(FOLDER / "sales_teams.csv")
    deals = pipeline.merge(teams, on="sales_agent", how="left", validate="many_to_one")
    deals = deals[deals["deal_stage"].isin(["Won", "Lost"])].copy()
    deals["close_quarter"] = deals["close_date"].dt.to_period("Q").dt.strftime("%Y-Q%q")
    return deals


deals = load_deals()
QUARTERS = sorted(deals["close_quarter"].unique(), reverse=True)  # most recent first
LATEST, PREVIOUS = QUARTERS[:2]


def filter_deals(office, manager):
    df = deals
    if office != ALL:
        df = df[df["regional_office"] == office]
    if manager != ALL:
        df = df[df["manager"] == manager]
    return df


def managers_in(office):
    return sorted(filter_deals(office, ALL)["manager"].unique())


def won_by_quarter(df):
    """Opportunities won per agent and quarter, best agent of the latest quarter first."""
    wins = (df[df["deal_stage"] == "Won"]
            .pivot_table(index="sales_agent", columns="close_quarter", values="opportunity_id",
                         aggfunc="count", fill_value=0)
            .reindex(columns=QUARTERS, fill_value=0))
    wins["Total"] = wins.sum(axis=1)
    return wins.reset_index().sort_values([LATEST, "sales_agent"], ascending=[False, True])


def style(fig, height):
    fig.update_layout(
        template="plotly_white", height=height, font=dict(family=FONT, size=13, color=MUTED),
        margin=dict(l=8, r=36, t=8, b=8), hoverlabel=dict(bgcolor="white", font_color=INK))
    return fig


def scorecard(df):
    won = df[df["deal_stage"] == "Won"]["close_quarter"].value_counts()
    now, before = int(won.get(LATEST, 0)), int(won.get(PREVIOUS, 0))
    change = now - before
    arrow = "▲" if change > 0 else "▼" if change < 0 else "■"
    color = GOOD if change > 0 else BAD if change < 0 else MUTED
    percent = f" ({change / before:+.1%})" if before else ""
    return [
        html.Div(f"{now:,}", style={"fontSize": 56, "fontWeight": 600, "lineHeight": 1.1}),
        html.Div([html.Span(f"{arrow} {change:+,}{percent}", style={"color": color, "fontWeight": 600}),
                  html.Span(f" vs {before:,} in {PREVIOUS}", style={"color": MUTED})]),
    ]


def pie_figure(df):
    counts = (df[df["close_quarter"] == LATEST]["deal_stage"].value_counts()
              .reindex(["Won", "Lost"], fill_value=0))
    fig = go.Figure(go.Pie(
        labels=counts.index, values=counts.values, sort=False, direction="clockwise",
        texttemplate="%{percent:.1%}", textfont=dict(size=15, color=["white", INK]),
        marker=dict(colors=[BLUE, ORANGE], line=dict(color="white", width=2)),
        hovertemplate="<b>%{value:,}</b> deals (%{percent:.1%})<br>%{label}<extra></extra>"))
    style(fig, 280)
    fig.update_layout(legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.05))
    return fig


def agent_figure(df):
    wins = won_by_quarter(df)
    fig = go.Figure(go.Bar(
        x=wins[LATEST], y=wins["sales_agent"], orientation="h", marker_color=BLUE,
        text=wins[LATEST], textposition="outside", cliponaxis=False,
        customdata=wins[[PREVIOUS]],
        hovertemplate=("<b>%{x}</b> won in " + LATEST + "<br>%{customdata[0]} won in " + PREVIOUS
                       + "<br>%{y}<extra></extra>")))
    style(fig, 24 * len(wins) + 40)
    fig.update_traces(marker_cornerradius=4)
    fig.update_layout(bargap=0.35)
    fig.update_xaxes(visible=False, rangemode="tozero")
    fig.update_yaxes(autorange="reversed", ticksuffix="  ", tickfont_color=INK)
    return fig


def agent_table(df):
    wins = won_by_quarter(df)
    cell = {"padding": "6px 12px", "textAlign": "right", "borderBottom": f"1px solid {GRID}",
            "fontVariantNumeric": "tabular-nums"}
    first = {**cell, "textAlign": "left"}
    header = ["Sales agent"] + list(wins.columns[1:])
    return html.Table(style={"borderCollapse": "collapse", "width": "100%"}, children=[
        html.Thead(html.Tr([html.Th(h, scope="col", style=cell if i else first)
                            for i, h in enumerate(header)])),
        html.Tbody([html.Tr([html.Td(v, style=cell if i else first) for i, v in enumerate(row)])
                    for row in wins.itertuples(index=False)]),
    ])


CARD = {"background": "white", "border": f"1px solid {GRID}", "borderRadius": 10, "padding": 20,
        "boxSizing": "border-box", "minWidth": 0}
LABEL = {"display": "block", "fontSize": 13, "color": MUTED, "marginBottom": 6}
HEADING = {"fontSize": 16, "margin": "0 0 12px"}
NO_BAR = {"displayModeBar": False}


def slicer(label, id_, options):
    return html.Div(style={"width": 220}, children=[
        html.Label(label, htmlFor=id_, style=LABEL),
        dcc.Dropdown(id=id_, options=options, value=ALL, clearable=False, searchable=False)])


app = Dash(__name__, title="CRM Sales Dashboard")
app.index_string = app.index_string.replace("<body>", '<body style="margin:0">')
app.layout = html.Div(
    style={"fontFamily": FONT, "color": INK, "background": "#f9f9f9", "padding": 24, "minHeight": "100vh"},
    children=html.Div(style={"maxWidth": 1120, "margin": "0 auto"}, children=[
        html.H1("CRM Sales Dashboard", style={"margin": "0 0 4px", "fontSize": 28}),
        html.P(f"Quarterly performance by sales agent, {LATEST}", style={"margin": "0 0 20px", "color": MUTED}),
        html.Div(style={"display": "flex", "flexWrap": "wrap", "gap": 16, "marginBottom": 20}, children=[
            slicer("Regional office", "office", [ALL] + sorted(deals["regional_office"].unique())),
            slicer("Manager", "manager", [ALL] + managers_in(ALL)),
        ]),
        html.Div(style={"display": "flex", "flexWrap": "wrap", "gap": 16, "alignItems": "flex-start"}, children=[
            html.Div(style={"flex": "1 1 260px", "minWidth": 0, "display": "grid",
                            "gridTemplateColumns": "minmax(0, 1fr)", "gap": 16}, children=[
                html.Div(style=CARD, children=[
                    html.H2("Opportunities won", style=HEADING), html.Div(id="scorecard")]),
                html.Div(style=CARD, children=[
                    html.H2("Won and lost deals", style=HEADING),
                    dcc.Graph(id="pie", config=NO_BAR)]),
            ]),
            html.Div(style={**CARD, "flex": "2 1 440px"}, children=[
                html.H2("Opportunities won by sales agent", style=HEADING),
                dcc.Graph(id="agents", config=NO_BAR)]),
        ]),
        html.Details(style={**CARD, "marginTop": 16}, children=[
            html.Summary("Opportunities won by quarter (table)", style={"cursor": "pointer", "fontWeight": 600}),
            html.Div(id="table", style={"marginTop": 12, "overflowX": "auto"})]),
        html.P("Quarters use the date each deal closed. The first recorded close is 1 March 2017, "
               "so 2017-Q1 covers one month only.", style={"color": MUTED, "fontSize": 13}),
    ]))


@app.callback(Output("manager", "options"), Output("manager", "value"),
              Input("office", "value"), Input("manager", "value"))
def update_managers(office, manager):
    managers = managers_in(office)
    return [ALL] + managers, manager if manager in managers else ALL


@app.callback(Output("scorecard", "children"), Output("pie", "figure"),
              Output("agents", "figure"), Output("table", "children"),
              Input("office", "value"), Input("manager", "value"))
def update_dashboard(office, manager):
    if manager not in managers_in(office):  # office just changed; manager resets to All
        manager = ALL
    df = filter_deals(office, manager)
    return scorecard(df), pie_figure(df), agent_figure(df), agent_table(df)


if __name__ == "__main__":
    app.run(debug=False)
