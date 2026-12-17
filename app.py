import os
import numpy as np
import streamlit as st
import pandas as pd
import preprocessor, helper
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import gaussian_kde

# for opening the web app in wide mode by default
page_icon = 'img/favicon.png' if os.path.exists('img/favicon.png') else None
st.set_page_config(page_title='Olympic Data Analytics', page_icon=page_icon, layout = 'wide', initial_sidebar_state = 'auto')


@st.cache_data
def load_data():
    """Load and preprocess the Olympic datasets in chunks to keep peak RAM low."""
    cols = ['Name', 'Sex', 'Age', 'Height', 'Weight', 'Team', 'NOC', 'Games', 'Year', 'Season', 'City', 'Sport', 'Event', 'Medal']
    chunks = [
        chunk[chunk['Season'] == 'Summer'].drop(columns=['Season'])
        for chunk in pd.read_csv('data/athlete_events.csv', usecols=cols, chunksize=50000)
    ]
    raw_df = pd.concat(chunks, ignore_index=True)
    regions = pd.read_csv('data/noc_regions.csv', usecols=['NOC', 'region'])
    return preprocessor.preprocess(raw_df, regions)


df = load_data()

st.sidebar.title('Olympics Data Analysis')
if os.path.exists('img/olympics.png'):
    st.sidebar.image('img/olympics.png')

user_menu = st.sidebar.radio(
    'Select an Option',
    ('Medal Tally', 'Overall Analysis', 'Country-wise Analysis', 'Athlete-wise Analysis')
)

# st.dataframe(df)

if user_menu == 'Medal Tally':
    st.sidebar.header('Medal Tally')
    years, country = helper.country_year_list(df)

    selected_year = st.sidebar.selectbox('Select Year', years)
    selected_country = st.sidebar.selectbox('Select Country', country)

    medal_tally = helper.fetch_medal_tally(df, selected_year, selected_country)

    if selected_year == 'Overall' and selected_country == 'Overall':
        st.title('Overall Tally')
    if selected_year != 'Overall' and selected_country == 'Overall':
        st.title('Medal Tally in ' + str(selected_year) + ' Olympics')
    if selected_year == 'Overall' and selected_country != 'Overall':
        st.title(selected_country + ' Overall Performance')
    if selected_year != 'Overall' and selected_country != 'Overall':
        st.title(selected_country + ' Performance in ' + str(selected_year) + ' Olympics')
    medal_tally.index = range(1, len(medal_tally) + 1)
    st.table(medal_tally)

if user_menu == 'Overall Analysis':
    editions = df['Year'].unique().shape[0] - 1
    cities = df['City'].unique().shape[0]
    sports = df['Sport'].unique().shape[0]
    events = df['Event'].unique().shape[0]
    athletes = df['Name'].unique().shape[0]
    nations = df['region'].nunique()

    st.title('Top Statistics')
    col1, col2, col3 = st.columns(3)
    with col1:
        st.header('Editions')
        st.title(editions)
    with col2:
        st.header('Hosts')
        st.title(cities)
    with col3:
        st.header('Sports')
        st.title(sports)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.header('Events')
        st.title(events)
    with col2:
        st.header('Nations')
        st.title(nations)
    with col3:
        st.header('Athletes')
        st.title(athletes)

    nations_over_time = helper.data_over_time(df, 'region')
    fig = px.line(nations_over_time, x="Edition", y="region")
    st.title('Participating Nations over the years')
    st.plotly_chart(fig)

    events_over_time = helper.data_over_time(df, 'Event')
    fig = px.line(events_over_time, x="Edition", y="Event")
    st.title('Events over the years')
    st.plotly_chart(fig)

    athletes_over_time = helper.data_over_time(df, 'Name')
    fig = px.line(athletes_over_time, x="Edition", y="Name")
    st.title('Athletes over the years')
    st.plotly_chart(fig)

    st.title('No. of Events over time(Every Sport)')
    fig, ax = plt.subplots(figsize=(16, 14))
    x = df.drop_duplicates(['Year', 'Sport', 'Event'])
    ax = sns.heatmap(
        x.pivot_table(index='Sport', columns='Year', values='Event', aggfunc='count').fillna(0).astype('int'),
        annot=True)
    st.pyplot(fig)
    plt.close(fig)

    st.title("Most successful Athletes")
    sport_list = df['Sport'].unique().tolist()
    sport_list.sort()
    sport_list.insert(0, 'Overall')

    selected_sport = st.selectbox('Select a Sport', sport_list)
    x = helper.most_successful(df, selected_sport)
    st.table(x)

if user_menu == 'Country-wise Analysis':
    st.sidebar.title('Country-wise Analysis')

    country_list = df['region'].dropna().unique().tolist()
    country_list.sort()

    selected_country = st.sidebar.selectbox('Select a Country',country_list)

    country_df = helper.yearwise_medal_tally(df,selected_country)
    fig = px.line(country_df, x="Year", y="Medal")
    st.title(selected_country + " Medal Tally over the years")
    st.plotly_chart(fig)

    st.title(selected_country + " excels in the following sports")
    pt = helper.country_event_heatmap(df,selected_country)
    if pt is None or pt.empty:
        st.write("No data available for selected country.")
    else:
        # Heatmap plot
        fig, ax = plt.subplots(figsize=(14, 10))
        ax = sns.heatmap(pt, annot=True)
        st.pyplot(fig)
        plt.close(fig)

    st.title("Top 10 athletes of " + selected_country)
    top10_df = helper.most_successful_countrywise(df,selected_country)
    st.table(top10_df)

def create_kde_figure(series_list, labels):
    """Build a Plotly KDE line chart using SciPy without relying on deprecated figure_factory.create_distplot."""
    valid = []
    for series, label in zip(series_list, labels):
        arr = series.dropna().to_numpy(dtype=float)
        if arr.size >= 2 and np.ptp(arr) > 0:
            valid.append((arr, label))

    fig = go.Figure()
    if not valid:
        return fig

    x_min = min(arr.min() for arr, _ in valid)
    x_max = max(arr.max() for arr, _ in valid)
    x_grid = np.linspace(x_min, x_max, 500)
    for arr, label in valid:
        kde = gaussian_kde(arr)
        fig.add_trace(go.Scatter(x=x_grid, y=kde(x_grid), mode='lines', name=label))
    return fig


if user_menu == 'Athlete-wise Analysis':
    athlete_df = df.drop_duplicates(subset=['Name', 'region'])

    x1 = athlete_df['Age'].dropna()
    x2 = athlete_df[athlete_df['Medal'] == 'Gold']['Age'].dropna()
    x3 = athlete_df[athlete_df['Medal'] == 'Silver']['Age'].dropna()
    x4 = athlete_df[athlete_df['Medal'] == 'Bronze']['Age'].dropna()

    fig = create_kde_figure([x1, x2, x3, x4], ['Overall Age', 'Gold Medalist', 'Silver Medalist', 'Bronze Medalist'])
    fig.update_layout(autosize=False, width=1000, height=600, xaxis_title="Age", yaxis_title="Density")
    st.title("Distribution of Age for winning medals")
    st.plotly_chart(fig)

    x = []
    name = []
    famous_sports = ['Basketball', 'Judo', 'Football', 'Tug-Of-War', 'Athletics',
                     'Swimming', 'Badminton', 'Sailing', 'Gymnastics',
                     'Art Competitions', 'Handball', 'Weightlifting', 'Wrestling',
                     'Water Polo', 'Hockey', 'Rowing', 'Fencing',
                     'Shooting', 'Boxing', 'Taekwondo', 'Cycling', 'Diving', 'Canoeing',
                     'Tennis', 'Golf', 'Softball', 'Archery',
                     'Volleyball', 'Synchronized Swimming', 'Table Tennis', 'Baseball',
                     'Rhythmic Gymnastics', 'Rugby Sevens',
                     'Beach Volleyball', 'Triathlon', 'Rugby', 'Polo', 'Ice Hockey']
    for sport in famous_sports:
        temp_df = athlete_df[athlete_df['Sport'] == sport]
        x.append(temp_df[temp_df['Medal'] == 'Gold']['Age'].dropna())
        name.append(sport)

    fig = create_kde_figure(x, name)
    fig.update_layout(autosize=False, width=1000, height=600, xaxis_title="Age", yaxis_title="Density")
    st.title("Distribution of Age w.r.t Sports(Gold Medalist)")
    st.plotly_chart(fig)

    sport_list = df['Sport'].unique().tolist()
    sport_list.sort()
    sport_list.insert(0, 'Overall')

    st.title('Height Vs Weight')
    selected_sport = st.selectbox('Select a Sport', sport_list)

    temp_df = helper.weight_v_height(df, selected_sport)
    fig,ax = plt.subplots()
    ax = sns.scatterplot(x=temp_df['Weight'], y=temp_df['Height'], hue=temp_df['Medal'], style=temp_df['Sex'], s=10)
    st.pyplot(fig)
    plt.close(fig)

    st.title("Men Vs Women Participation Over the Years")
    final = helper.men_vs_women(df)
    fig = px.line(final, x="Year", y=["Male", "Female"])
    fig.update_layout(autosize=False, width=1000, height=600)
    st.plotly_chart(fig)

# Add a horizontal line (separator) in the sidebar
st.sidebar.markdown("<hr>", unsafe_allow_html=True)
st.sidebar.markdown("Project by: Harshita,Himesh,Jaskaran Singh")

# Add your contact links in a list
contact_links = [
    {"text": "Jaskaran's Email", "link": "https://mail.google.com/mail/?view=cm&fs=1&to=jaskaransing2007@gmail.com"},
    {"text": "Harshita's Email", "link": "https://mail.google.com/mail/?view=cm&fs=1&to=harshitakheterpal272005@gmail.com"},
    {"text": "Himesh's Email", "link": "https://mail.google.com/mail/?view=cm&fs=1&to=sharmahimesh801@gmail.com"}

    ]

# Display the contact links in the sidebar
for link in contact_links:
    st.sidebar.markdown(f"[{link['text']}]({link['link']})")