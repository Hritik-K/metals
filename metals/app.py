from dash import Dash, html, dcc, callback, Output, Input
import plotly.express as px
import pandas as pd

from data import DataLoader

df = DataLoader().load_metals_prices(metal='gold')
app = Dash()

# Requires Dash 2.17.0 or later

app.layout = [
    html.H1(children="Metals Prices Dashboard", style={'textAlign': 'center'}),
    dcc.Dropdown(["gold","silver","platinum","palladium"],'gold',id='dropdown-selection-metal'),
    dcc.Graph(id='graph-content')
]


@callback(
    Output('graph-content', 'figure'),
    Input('dropdown-selection-metal', 'value')
)
def update_graph(value):
    dff = df[value]
    return px.line(dff, y=value)

if __name__ == '__main__':
    app.run(debug=True)
