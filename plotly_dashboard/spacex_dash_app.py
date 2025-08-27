# Import required libraries
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the airline data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Get unique launch sites for dropdown options
launch_sites = spacex_df['Launch Site'].unique().tolist()

# Create a dash application
app = dash.Dash(__name__)

# Add custom CSS
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body { font-size: 14px !important; }
            .Select-control { font-size: 13px !important; height: 38px !important; }
            .Select-placeholder { font-size: 13px !important; }
            .Select-menu-outer { font-size: 13px !important; }
            .Select-option { font-size: 13px !important; padding: 8px 12px !important; }
            .rc-slider-mark-text { font-size: 11px !important; }
            .dash-graph { font-size: 12px !important; }
            /* Fix for Plotly graphs */
            .plotly .gtitle { font-size: 16px !important; }
            .plotly .xtick text, .plotly .ytick text { font-size: 11px !important; }
            .plotly .legend text { font-size: 11px !important; }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Create an app layout
app.layout = html.Div([
    # Header
    html.Div([
        html.H1('SpaceX Launch Records Dashboard',
                style={'textAlign': 'center', 'color': '#503D36', 'font-size': '32px', 'margin': '20px 0'})
    ], style={'margin-bottom': '30px'}),
    
    # Dropdown section
    html.Div([
        html.Label('Select Launch Site:', style={'font-weight': 'bold', 'font-size': '16px', 'margin-bottom': '10px', 'display': 'block'}),
        dcc.Dropdown(id='site-dropdown',
                    options=[{'label': 'All Sites', 'value': 'ALL'}] +
                           [{'label': site, 'value': site} for site in launch_sites],
                    value='ALL',
                    placeholder='Select a Launch Site here',
                    searchable=True,
                    style={'font-size': '13px', 'height': '38px'}
                    )
    ], style={'margin': '0 20px 30px 20px'}),

    # Pie chart section
    html.Div([
        dcc.Graph(id='success-pie-chart')
    ], style={'margin': '0 20px 30px 20px', 'border': '1px solid #ddd', 'border-radius': '5px', 'padding': '10px'}),

    # Payload slider section
    html.Div([
        html.Label('Payload Range (Kg):', style={'font-weight': 'bold', 'font-size': '16px', 'margin-bottom': '20px', 'display': 'block'}),
        dcc.RangeSlider(id='payload-slider',
                       min=0, max=10000, step=1000,
                       marks={0: {'label': '0', 'style': {'font-size': '12px'}},
                              2500: {'label': '2500', 'style': {'font-size': '12px'}},
                              5000: {'label': '5000', 'style': {'font-size': '12px'}},
                              7500: {'label': '7500', 'style': {'font-size': '12px'}},
                              10000: {'label': '10000', 'style': {'font-size': '12px'}}},
                       value=[min_payload, max_payload])
    ], style={'margin': '0 20px 40px 20px', 'padding': '0 20px'}),

    # Scatter chart section
    html.Div([
        dcc.Graph(id='success-payload-scatter-chart')
    ], style={'margin': '0 20px 30px 20px', 'border': '1px solid #ddd', 'border-radius': '5px', 'padding': '10px'})

], style={'font-family': 'Arial, sans-serif', 'max-width': '1200px', 'margin': '0 auto', 'padding': '20px'})

# TASK 5: Add a callback function for `site-dropdown` as input, `success-pie-chart` as output
@app.callback(Output(component_id='success-pie-chart', component_property='figure'),
              Input(component_id='site-dropdown', component_property='value'))
def get_pie_chart(entered_site):
    filtered_df = spacex_df
    if entered_site == 'ALL':
        fig = px.pie(spacex_df, values='class', 
        names='Launch Site', 
        title='Total Success Launches By Site')
        fig.update_layout(title_font_size=14, font_size=10)
        return fig
    else:
        # Filter dataframe for selected site
        filtered_df = spacex_df[spacex_df['Launch Site'] == entered_site]
        # Create pie chart for success vs failed launches
        fig = px.pie(filtered_df, 
                    names=filtered_df['class'].map({0: 'Failed', 1: 'Success'}), 
                    title=f"Total Success Launches for site {entered_site}")
        fig.update_layout(title_font_size=14, font_size=10)
        return fig

# TASK 6: Add a callback function for `site-dropdown` and `payload-slider` as inputs, `success-payload-scatter-chart` as output
@app.callback(Output(component_id='success-payload-scatter-chart', component_property='figure'),
              [Input(component_id='site-dropdown', component_property='value'), 
               Input(component_id="payload-slider", component_property="value")])
def get_scatter_chart(entered_site, payload_range):
    filtered_df = spacex_df
    # Filter by payload range
    filtered_df = filtered_df[(filtered_df['Payload Mass (kg)'] >= payload_range[0]) & 
                              (filtered_df['Payload Mass (kg)'] <= payload_range[1])]
    
    if entered_site == 'ALL':
        fig = px.scatter(filtered_df, 
                        x='Payload Mass (kg)', 
                        y='class',
                        color='Booster Version Category',
                        title='Correlation between Payload and Success for all Sites')
        fig.update_layout(title_font_size=14, font_size=10, xaxis_title_font_size=12, yaxis_title_font_size=12)
        return fig
    else:
        # Filter by selected site
        filtered_df = filtered_df[filtered_df['Launch Site'] == entered_site]
        fig = px.scatter(filtered_df, 
                        x='Payload Mass (kg)', 
                        y='class',
                        color='Booster Version Category',
                        title=f'Correlation between Payload and Success for site {entered_site}')
        fig.update_layout(title_font_size=14, font_size=10, xaxis_title_font_size=12, yaxis_title_font_size=12)
        return fig


# Run the app
if __name__ == '__main__':
    app.run(debug=True)
