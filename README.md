# 🎬 Movie Recommender System

An end-to-end machine learning project that recommends movies based on user preferences using content-based filtering techniques.

## 🚀 Features

- 📊 Content-Based Filtering using TF-IDF on genres, cast, crew, and plot descriptions
- 💾 Pre-trained models with 4806 movies
- 🌐 Interactive web app interface using Streamlit
- 🎨 Movie poster integration with TMDB API
- 🛠️ Error handling and robust API calls
- 📱 Responsive UI with modern design

## 🧠 How It Works

This system uses **Content-Based Filtering** to recommend movies similar to one the user liked based on:
- Movie genres
- Cast members
- Director information  
- Plot descriptions (overview)
- Keywords

The system creates a similarity matrix using cosine similarity on TF-IDF vectors of combined movie features.

## 📁 Project Structure

```
movie_recommendation_system-main/
│
├── data/                          # Dataset files
│   ├── tmdb_5000_credits.csv     # Movie credits data
│   └── tmdb_5000_movies.csv      # Movie metadata
│
├── models/                        # Pre-trained models
│   ├── movies_dict.pkl           # Movies dictionary
│   ├── movies.pkl                # Movies dataframe
│   └── similarity.pkl            # Similarity matrix
│
├── notebook/                      # Jupyter notebook
│   └── movie-recommender-system.ipynb
│
├── movie-recommender-system/      # Training scripts
│   └── movie-recommender-system.py
│
├── main.py                       # Streamlit web app
├── test_app.py                   # Test script
├── requirements.txt              # Dependencies
├── .env                         # Environment variables
└── README.md                    # This file
```

## 📦 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd movie_recommendation_system-main
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure TMDB API (Optional):**
   - Get a free API key from [TMDB](https://www.themoviedb.org/settings/api)
   - Update the `.env` file with your API key:
     ```
     TMDB_API_KEY=your_actual_api_key_here
     ```

## 🚀 Usage

### Running the Web App

```bash
streamlit run main.py
```

The app will open in your browser at `http://localhost:8501`

### Testing the System

```bash
python test_app.py
```

### Training New Models (Optional)

If you want to retrain the models with new data:

```bash
cd movie-recommender-system
python movie-recommender-system.py
```

## 🎯 How to Use

1. **Select a Movie:** Choose any movie from the dropdown menu
2. **Get Recommendations:** Click "Get Recommendations" button
3. **View Results:** Browse through 5 similar movies with posters and similarity scores

## 🔧 Troubleshooting

### Common Issues

1. **NumPy Compatibility Error:**
   - The requirements.txt has been updated to use NumPy < 2.0.0
   - Run `pip install -r requirements.txt` to fix

2. **API Key Issues:**
   - The app works without an API key (shows placeholder images)
   - For real movie posters, configure your TMDB API key in `.env`

3. **Model Loading Errors:**
   - Ensure the `models/` directory contains the required `.pkl` files
   - Run the training script if models are missing

## 📊 Dataset

Uses the TMDB 5000 movies dataset:
- **Source:** [Kaggle - TMDB Movie Metadata](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata)
- **Size:** 4806 movies
- **Features:** Genres, cast, crew, overview, keywords, etc.

## Future Scope
1. Create login and signup functionality.
2. Add rating and feedback mechanism.
3. Personalized recommendations using collaborative filtering.
