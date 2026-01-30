import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Set page configuration
st.set_page_config(page_title="Netflix Dashboard", layout="wide", initial_sidebar_state="expanded")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('netflix_titles.csv', encoding='latin1')
    # Clean up the dataframe - remove extra empty columns
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    return df

df = load_data()

# Title
st.title("📺 Netflix Content Dashboard")
st.markdown("---")

# Sidebar filters
with st.sidebar:
    st.header("Filters")
    
    content_type = st.multiselect(
        "Content Type",
        options=df['type'].unique(),
        default=df['type'].unique()
    )
    
    rating = st.multiselect(
        "Rating",
        options=sorted(df['rating'].dropna().unique()),
        default=sorted(df['rating'].dropna().unique())
    )

# Filter data based on selections
filtered_df = df[
    (df['type'].isin(content_type)) &
    (df['rating'].isin(rating))
]

# Key metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Content", len(filtered_df))

with col2:
    movies = len(filtered_df[filtered_df['type'] == 'Movie'])
    st.metric("Movies", movies)

with col3:
    tv_shows = len(filtered_df[filtered_df['type'] == 'TV Show'])
    st.metric("TV Shows", tv_shows)

with col4:
    countries = filtered_df['country'].str.split(',').explode().nunique()
    st.metric("Countries", int(countries))

st.markdown("---")

# Row 1: Content Type Distribution
col1, col2 = st.columns(2)

with col1:
    fig1 = px.pie(
        filtered_df,
        names='type',
        title='Content Distribution',
        hole=0.3
    )
    st.plotly_chart(fig1)

with col2:
    # Top 10 Ratings
    rating_counts = filtered_df['rating'].value_counts().head(10)
    fig2 = px.bar(
        x=rating_counts.index,
        y=rating_counts.values,
        title='Top 10 Content Ratings',
        labels={'x': 'Rating', 'y': 'Count'}
    )
    st.plotly_chart(fig2)

# Row 2: Release Year Trend
col1, col2 = st.columns(2)

with col1:
    year_counts = filtered_df['release_year'].value_counts().sort_index()
    fig3 = px.line(
        x=year_counts.index,
        y=year_counts.values,
        title='Content Added Over Years',
        labels={'x': 'Release Year', 'y': 'Count'},
        markers=True
    )
    st.plotly_chart(fig3)

with col2:
    # Top 10 Countries
    countries_list = filtered_df['country'].str.split(',').explode().str.strip()
    top_countries = countries_list.value_counts().head(10)
    fig4 = px.bar(
        x=top_countries.index,
        y=top_countries.values,
        title='Top 10 Countries',
        labels={'x': 'Country', 'y': 'Count'}
    )
    st.plotly_chart(fig4)

# Row 3: Genre Analysis
st.subheader("Genre Analysis")
genres_list = filtered_df['listed_in'].str.split(',').explode().str.strip()
top_genres = genres_list.value_counts().head(15)
fig5 = px.bar(
    x=top_genres.values,
    y=top_genres.index,
    title='Top 15 Genres',
    labels={'x': 'Count', 'y': 'Genre'},
    orientation='h'
)
st.plotly_chart(fig5)

# Row 4: Data Table
st.subheader("Detailed Content List")
st.dataframe(
    filtered_df[['title', 'type', 'release_year', 'rating', 'duration', 'listed_in']].head(50)
)

st.markdown("---")
st.caption("Data Source: Netflix Titles Dataset | Dashboard created with Streamlit")
