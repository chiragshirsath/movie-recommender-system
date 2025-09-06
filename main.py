import streamlit as st
import pickle
import pandas as pd
import requests
import os
import time
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from functools import lru_cache

load_dotenv()
api_key = os.getenv("TMDB_API_KEY")

def create_session_with_retries():
    """Create a requests session with retry strategy"""
    session = requests.Session()
    
    # Define retry strategy
    retry_strategy = Retry(
        total=3,  # Total number of retries
        backoff_factor=1,  # Wait time between retries: {backoff factor} * (2 ** ({number of total retries} - 1))
        status_forcelist=[429, 500, 502, 503, 504],  # HTTP status codes to retry on
        allowed_methods=["HEAD", "GET", "OPTIONS"]  # HTTP methods to retry
    )
    
    # Mount adapter with retry strategy
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    return session

@lru_cache(maxsize=1000)
def fetch_poster(movie_id, max_retries=3, timeout=10):
    """Fetch movie poster with retry logic and better error handling"""
    try:
        if not api_key or api_key == "your_tmdb_api_key_here":
            return "https://via.placeholder.com/500x750?text=No+API+Key"
        
        # Create session with retry strategy
        session = create_session_with_retries()
        
        # Add timeout and headers for better reliability
        headers = {
            'User-Agent': 'Movie-Recommender-System/1.0',
            'Accept': 'application/json'
        }
        
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}&language=en-US"
        
        for attempt in range(max_retries):
            try:
                res = session.get(url, headers=headers, timeout=timeout)
                res.raise_for_status()
                data = res.json()
                
                if "poster_path" in data and data["poster_path"]:
                    return "https://image.tmdb.org/t/p/w500" + data["poster_path"]
                else:
                    return "https://via.placeholder.com/500x750?text=No+Poster"
                    
            except (requests.exceptions.ConnectionError, 
                    requests.exceptions.Timeout,
                    requests.exceptions.RequestException) as e:
                
                if attempt < max_retries - 1:
                    # Wait before retrying (exponential backoff)
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue
                else:
                    # All retries failed
                    st.warning(f"⚠️ Could not fetch poster for movie ID {movie_id} after {max_retries} attempts. Using placeholder.")
                    return "https://via.placeholder.com/500x750?text=Connection+Error"
                    
    except Exception as e:
        st.warning(f"⚠️ Unexpected error fetching poster for movie ID {movie_id}: {str(e)}")
        return "https://via.placeholder.com/500x750?text=Error+Loading+Poster"


def recommend(movie):
    try:
        movie_matches = movies[movies['title'] == movie]
        if movie_matches.empty:
            st.error(f"Movie '{movie}' not found in the database.")
            return [], []
        
        movie_index = movie_matches.index[0]
        distances = similarity[movie_index]
        movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
        
        recommended_movies = []
        recommended_movies_posters = []
        
        # Create progress bar for poster loading
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, movie_idx in enumerate(movies_list):
            movie_id = movies.iloc[movie_idx[0]].movie_id
            movie_title = movies.iloc[movie_idx[0]].title
            
            recommended_movies.append(movie_title)
            
            # Update progress
            progress = (i + 1) / len(movies_list)
            progress_bar.progress(progress)
            status_text.text(f"Loading poster for: {movie_title}")
            
            # Fetch poster with retry logic
            poster_url = fetch_poster(movie_id, max_retries, timeout_seconds)
            recommended_movies_posters.append(poster_url)
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        
        return recommended_movies, recommended_movies_posters
    except Exception as e:
        st.error(f"Error generating recommendations: {str(e)}")
        return [], []

# Load data with error handling
try:
    movies_dict = pickle.load(open('models/movies_dict.pkl', 'rb'))
    movies = pd.DataFrame(movies_dict)
    similarity = pickle.load(open('models/similarity.pkl', 'rb'))
except FileNotFoundError as e:
    st.error(f"Required model files not found: {str(e)}")
    st.error("Please make sure the models directory contains movies_dict.pkl and similarity.pkl files.")
    st.stop()
except Exception as e:
    st.error(f"Error loading model files: {str(e)}")
    st.stop()

st.title('🎬 Movie Recommender System')
st.markdown("---")

# API Key status
if not api_key or api_key == "your_tmdb_api_key_here":
    st.warning("⚠️ TMDB API key not configured. Movie posters will show placeholder images.")
    st.info("To enable movie posters, please:")
    st.info("1. Get a free API key from https://www.themoviedb.org/settings/api")
    st.info("2. Update the .env file with your API key")
    st.markdown("---")
else:
    st.success("✅ TMDB API key configured. Movie posters will be loaded from TMDB.")
    st.markdown("---")

# Advanced settings (collapsible)
with st.expander("⚙️ Advanced Settings"):
    st.write("**Connection Settings:**")
    max_retries = st.slider("Max retry attempts for poster loading", 1, 5, 3, 
                           help="Number of times to retry if poster loading fails")
    timeout_seconds = st.slider("Request timeout (seconds)", 5, 30, 10,
                               help="How long to wait for each API request")
    
    if st.button("🔄 Clear Poster Cache"):
        fetch_poster.cache_clear()
        st.success("Poster cache cleared! Posters will be reloaded on next request.")
    
    st.write("**Cache Status:**")
    cache_info = fetch_poster.cache_info()
    st.write(f"- Cached posters: {cache_info.hits} hits, {cache_info.misses} misses")
    st.write(f"- Cache size: {cache_info.currsize}/{cache_info.maxsize}")
    
    st.markdown("---")

movie_name = st.selectbox(
    '🎭 Which movie would you like to get recommendations for?',
    movies['title'].values,
    help="Select a movie from the dropdown to get similar movie recommendations"
)

if st.button('🔍 Get Recommendations', type="primary"):
    with st.spinner('Finding similar movies...'):
        names, posters = recommend(movie_name)
    
    if names and posters:
        st.success(f"Found {len(names)} similar movies!")
        st.markdown("---")
        
        # Create tabs for recommendations
        tab_names = [f"🎬 {name}" for name in names]
        tabs = st.tabs(tab_names)
        
        for i, (tab, name, poster) in enumerate(zip(tabs, names, posters)):
            with tab:
                st.header(name)
                st.image(poster, width=300)
                st.write(f"**Similarity Rank:** {i+1}")
    else:
        st.error("No recommendations could be generated. Please try a different movie.")