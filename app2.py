import streamlit as st
import pickle
import pandas as pd
import requests

DEFAULT_POSTER = "https://via.placeholder.com/500x750?text=No+Image"
OMDB_API_KEY = "a125f4a2"

def fetch_poster_omdb(title):
    try:
        url = f"http://www.omdbapi.com/?t={title}&apikey={OMDB_API_KEY}"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        poster_url = data.get("Poster")
        if poster_url and poster_url != "N/A":
            return poster_url
        else:
            return DEFAULT_POSTER
    except requests.exceptions.RequestException as e:
        print("OMDb API Error:", e)
        return DEFAULT_POSTER

def recommend(movie):
    if movie not in movies['title'].values:
        return [], []
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    for i in movies_list:
        title = movies.iloc[i[0]].title
        recommended_movies.append(title)
        recommended_movies_posters.append(fetch_poster_omdb(title))
    return recommended_movies, recommended_movies_posters

movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open('similarity.pkl', 'rb'))

# --- Streamlit UI ---
st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

# Custom CSS for card styling
st.markdown("""
    <style>
    .movie-card {
        background-color: #1e1e1e;
        border-radius: 10px;
        padding: 10px;
        margin: 10px;
        text-align: center;
        transition: transform 0.2s;
    }
    .movie-card:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    }
    .movie-title {
        font-weight: bold;
        font-size: 16px;
        color: #f5f5f5;
        margin-top: 8px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🎬 Movie Recommender System ")
selected_movie_name = st.selectbox("Select a movie:", movies['title'].values)

if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)
    if not names:
        st.warning("No recommendations found.")
    else:
        cols = st.columns(len(names))
        for idx, col in enumerate(cols):
            with col:
                # Card layout
                st.markdown("<div class='movie-card'>", unsafe_allow_html=True)
                st.image(posters[idx], width=250)  # fixed width for consistency
                st.markdown(f"<div class='movie-title'>{names[idx]}</div>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
