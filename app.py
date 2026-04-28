import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# page config
st.set_page_config(page_title="Season Trends in Traffic Accident Across U.S. Geographic Regions", layout="wide")

# add title
st.title("US Traffic Accident Severity (2016-2023)")
st.markdown("""
Investigating how seasonal & weather trends influence differences in traffic accident frequency and severity across U.S. geographic regions.
""")

# load us map data
@st.cache_data
def load_data():
    df = pd.read_csv('dashboard_data.csv') 
    return df

dashboard_df = load_data()

#load heatmap data
@st.cache_data
def load_heatmap_data():
    return pd.read_csv('heatmap_data.csv')

heatmap_df = load_heatmap_data()



#1 Interactive heatmap
st.header("When do severe accidents occur?")
st.write("Use the dropdown on the map to view severe accident frequency for different US Regions. Hover over a block to see the # of severe accidents during that hour for that month.")

#all regions--group by hour, month, sum accidents, unstack and fill with 0 if no accidents in that hour/month
all_agg = heatmap_df.groupby(['Hour', 'Month'])['Severe_Crashes'].sum().unstack(fill_value=0)

# create matrix for each region with accidents for that region, fill w/0 if no accidents
ne_agg = heatmap_df[heatmap_df['US Region'] == 'Northeast'].groupby(['Hour', 'Month'])['Severe_Crashes'].sum().unstack(fill_value=0)
mw_agg = heatmap_df[heatmap_df['US Region'] == 'Midwest'].groupby(['Hour', 'Month'])['Severe_Crashes'].sum().unstack(fill_value=0)
so_agg = heatmap_df[heatmap_df['US Region'] == 'South'].groupby(['Hour', 'Month'])['Severe_Crashes'].sum().unstack(fill_value=0)
we_agg = heatmap_df[heatmap_df['US Region'] == 'West'].groupby(['Hour', 'Month'])['Severe_Crashes'].sum().unstack(fill_value=0)


'''build figure && set up traces
set color intensity to percentage values for hour+month
set to display hour+month stats on hover'''
fig1 = go.Figure()

#1 all regions
fig1.add_trace(go.Heatmap(
    z=all_agg.values, x=all_agg.columns, y=all_agg.index, #set z=# accidents, x=month, y=hour
    colorscale='haline', name='All Regions', visible=True, #default view
    hovertemplate='Month: %{x}<br>Hour: %{y}:00<br>Severe Crashes: %{z}<extra></extra>' #display # accidents on hover
))

#2 northeast
fig1.add_trace(go.Heatmap(
    z=ne_agg.values, x=ne_agg.columns, y=ne_agg.index,
    colorscale='haline', name='Northeast', visible=False,
    hovertemplate='Month: %{x}<br>Hour: %{y}:00<br>Severe Crashes: %{z}<extra></extra>'
))

#3 midwest
fig1.add_trace(go.Heatmap(
    z=mw_agg.values, x=mw_agg.columns, y=mw_agg.index,
    colorscale='haline', name='Midwest', visible=False,
    hovertemplate='Month: %{x}<br>Hour: %{y}:00<br>Severe Crashes: %{z}<extra></extra>'
))

#3 south
fig1.add_trace(go.Heatmap(
    z=so_agg.values, x=so_agg.columns, y=so_agg.index,
    colorscale='haline', name='South', visible=False,
    hovertemplate='Month: %{x}<br>Hour: %{y}:00<br>Severe Crashes: %{z}<extra></extra>'
))

#4 west
fig1.add_trace(go.Heatmap(
    z=we_agg.values, x=we_agg.columns, y=we_agg.index,
    colorscale='haline', name='West', visible=False,
    hovertemplate='Month: %{x}<br>Hour: %{y}:00<br>Severe Crashes: %{z}<extra></extra>'
))


'''layout
dropdown behavior & choices'''
fig1.update_layout(
    title_text='Severe Accident Volume by Time and Month',
    height=750, width=1000, #fig size
    xaxis_title='Month of the Year',
    xaxis=dict( #set ticks to month of the year
        tickmode='array',
        tickvals=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        ticktext=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    ),
    yaxis_title='Hour of the Day (0-23)',
    yaxis=dict(autorange='reversed', dtick=1), #y to 0-23 for hours, reversed so 0 at top
    updatemenus=[
        dict( #set dropdown placement
            active=0, #first button active
            x=1.15,
            y=1,
            buttons=[  ## dropdown choices
                dict(label="All Regions", method="update",
                     args=[{"visible": [True, False, False, False, False]},
                           {"title": "Severe Accident Volume by Time and Month (All Regions)"}]),
                dict(label="Northeast", method="update",
                     args=[{"visible": [False, True, False, False, False]},
                           {"title": "Severe Accident Volume by Time and Month (Northeast)"}]),
                dict(label="Midwest", method="update",
                     args=[{"visible": [False, False, True, False, False]},
                           {"title": "Severe Accident Volume by Time and Month (Midwest)"}]),
                dict(label="South", method="update",
                     args=[{"visible": [False, False, False, True, False]},
                           {"title": "Severe Accident Volume by Time and Month (South)"}]),
                dict(label="West", method="update",
                     args=[{"visible": [False, False, False, False, True]},
                           {"title": "Severe Accident Volume by Time and Month (West)"}])
            ]
        )
    ]
)

st.plotly_chart(fig1, use_container_width=True)


# 2. Interactive US Map
st.header("Where are the most severe accidents happening?")
st.write("Use the dropdown on the map to see how different weather conditions shift the concentration of severe accidents. Hover over the state to see what percentage of accidents are severe when weather condition is present.")

# interactive map
# sum totals for each state
state_all = dashboard_df.groupby('State')[['Total', 'Severe_Count']].sum().reset_index()
state_all['Pct_Severe'] = (state_all['Severe_Count'] / state_all['Total']) * 100

# filter for rain, sum totals
state_rain = dashboard_df[dashboard_df['Rain'] == True].groupby('State')[['Total', 'Severe_Count']].sum().reset_index()
state_rain['Pct_Severe'] = (state_rain['Severe_Count'] / state_rain['Total']) * 100

# filter for snow/ice, sum totals
state_snow = dashboard_df[dashboard_df['Snow/Ice'] == True].groupby('State')[['Total', 'Severe_Count']].sum().reset_index()
state_snow['Pct_Severe'] = (state_snow['Severe_Count'] / state_snow['Total']) * 100

# filter for windy, sum totals
state_wind = dashboard_df[dashboard_df['Windy'] == True].groupby('State')[['Total', 'Severe_Count']].sum().reset_index()
state_wind['Pct_Severe'] = (state_wind['Severe_Count'] / state_wind['Total']) * 100

# filter for cloudy, sum totals
state_cloudy = dashboard_df[dashboard_df['Cloudy'] == True].groupby('State')[['Total', 'Severe_Count']].sum().reset_index()
state_cloudy['Pct_Severe'] = (state_cloudy['Severe_Count'] / state_cloudy['Total']) * 100

# filter for low visability, sum totals
state_low_vis = dashboard_df[dashboard_df['Low Visibility'] == True].groupby('State')[['Total', 'Severe_Count']].sum().reset_index()
state_low_vis['Pct_Severe'] = (state_low_vis['Severe_Count'] / state_low_vis['Total']) * 100

# build plotly figure
fig2 = go.Figure()

# add #1 All weather
fig2.add_trace(go.Choropleth(
    locations=state_all['State'], ##aggregated w/percentage
    z=state_all['Pct_Severe'], 
    locationmode='USA-states',
    colorscale='Greens',
    name='All Weather',
    colorbar_title="% Severe",
    hovertemplate='<b>%{location}</b><br>Severe Accidents: %{z:.1f}%<extra></extra>', #display state percentage & remove trace name
    visible=True #default view
))

# add #2 Rain
fig2.add_trace(go.Choropleth(
    locations=state_rain['State'],
    z=state_rain['Pct_Severe'],
    locationmode='USA-states',
    colorscale='Blues', 
    name='Rain',
    colorbar_title="% Severe",
    hovertemplate='<b>%{location}</b><br>Severe in Rain: %{z:.1f}%<extra></extra>',
    visible=False
))

# add #3 Snow/ice
fig2.add_trace(go.Choropleth(
    locations=state_snow['State'],
    z=state_snow['Pct_Severe'],
    locationmode='USA-states',
    colorscale='Purples',
    name='Snow/Ice',
    colorbar_title="% Severe",
    hovertemplate='<b>%{location}</b><br>Severe in Snow/Ice: %{z:.1f}%<extra></extra>',
    visible=False
))

# add #4 Windy weather
fig2.add_trace(go.Choropleth(
    locations=state_wind['State'],
    z=state_wind['Pct_Severe'],
    locationmode='USA-states',
    colorscale='amp',
    name='Windy',
    colorbar_title="% Severe",
    hovertemplate='<b>%{location}</b><br>Severe in Windy: %{z:.1f}%<extra></extra>',
    visible=False
))

# add #5 Cloudy weather
fig2.add_trace(go.Choropleth(
    locations=state_cloudy['State'],
    z=state_cloudy['Pct_Severe'],
    locationmode='USA-states',
    colorscale='peach',
    name='Cloudy',
    colorbar_title="% Severe",
    hovertemplate='<b>%{location}</b><br>Severe in Cloudy: %{z:.1f}%<extra></extra>',
    visible=False
))

# add #6 low visibility
fig2.add_trace(go.Choropleth(
    locations=state_low_vis['State'],
    z=state_low_vis['Pct_Severe'],
    locationmode='USA-states',
    colorscale='turbid',
    name='Low Visibility',
    colorbar_title="% Severe",
    hovertemplate='<b>%{location}</b><br>Severe in Low Visibility: %{z:.1f}%<extra></extra>',
    visible=False
))

# add dropdown
fig2.update_layout(
    title_text='Percentage of Severe Accidents by State',
    height=750, width=1000, #fig dimensions
    geo_scope='usa',
    margin={"r":0,"t":50,"l":0,"b":0},
    updatemenus=[
        dict(    #set location
            type="dropdown",
            direction="down",
            x=0.01,
            xanchor="left",
            y=0.99,
            yanchor="top",
            buttons=list([   #dropdown choices
                dict(
                    label="All Weather",
                    method="update",
                    args=[{"visible": [True, False, False, False, False, False]}, #1
                          {"title": "Percentage of Severe Accidents by State"}]
                ),
                dict(
                    label="Rain",
                    method="update",
                    args=[{"visible": [False, True, False, False, False, False]}, #2
                          {"title": "Percentage of Severe Accidents by State in Rainy Conditions"}]
                ),
                dict(
                    label="Snow/Ice",
                    method="update",
                    args=[{"visible": [False, False, True, False, False, False]}, #3
                          {"title": "Percentage of Severe Accidents by State Snowy & Icy Conditions"}]
                ),
                dict(
                    label="Windy",
                    method="update",
                    args=[{"visible": [False, False, False, True, False, False]}, #4
                          {"title": "Percentage of Severe Accidents by State in Windy Conditions"}]
                ),
                dict(
                    label="Cloudy",
                    method="update",
                    args=[{"visible": [False, False, False, False, True, False]}, #5
                          {"title": "Percentage of Severe Accidents by State in Cloudy Conditions"}]
                ),
                dict(
                    label="Low Visibility",
                    method="update",
                    args=[{"visible": [False, False, False, False, False, True]}, #6
                          {"title": "Percentage of Severe Accidents by State in Low Visibility Conditions"}]
                ),
            ]),
        )
    ]
)

#display plot
st.plotly_chart(fig2, use_container_width=True)

# 3 - weather plots
st.header("The Impact of Weather on Accident Severity")
col1, col2 = st.columns(2)

with col1:
    st.subheader("Weather Impact?")
    st.write("US Accident data suggests no correlation between accident severity and temperature, barometric pressure, humidity or wind speed.")
    
    # display multiline
    st.image("violin-weather-metrics.png", use_column_width=True)

with col2:
    st.subheader("Driver Risk Compensation")
    st.write("Accidents tend to have a more severe impact on traffic in rainy conditions, but drivers adjust speed & drive more carefully in severe weather conditions.")
    
    # Display dumbbell
    st.image("hline-pctsevere-byweathercond.png", use_column_width=True)