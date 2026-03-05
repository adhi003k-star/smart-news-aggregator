import streamlit as st
import requests

# 🔑 Your NewsAPI Key
API_KEY = "452f1ece15884a9a9d771330fa0d3ea5"
TOP_HEADLINES_URL = "https://newsapi.org/v2/top-headlines"
EVERYTHING_URL = "https://newsapi.org/v2/everything"

# Categories & Subcategories
categories = {
    "All": [],
    "Technology": ["AI", "AgriTech", "SpaceTech", "IT", "Cyber Security", "Gadgets", "Blockchain", "Software"],
    "Sports": ["Cricket", "Football", "Olympics", "Tennis", "Basketball", "Hockey", "Badminton", "Athletics"],
    "Business": ["Finance", "Startups", "Markets", "Real Estate", "Economy", "E-commerce", "Trade", "Banking"],
    "Science": ["Space", "Biotech", "Environment", "Physics", "Research", "Astronomy", "Chemistry", "Nanotech"],
    "Health": ["Medicine", "Nutrition", "Mental Health", "Fitness", "COVID-19", "Healthcare Tech", "Diseases"],
    "Entertainment": ["Movies", "Music", "TV Shows", "Celebrities", "Gaming", "Theatre", "OTT", "Fashion"],
    "General": ["Politics", "Weather", "Culture", "Lifestyle", "Education", "Travel", "Social Issues"]
}

# Countries with "All Countries" option
countries = {
    "All Countries": None,  # special case for global news
    "United States": "us",
    "India": "in",
    "United Kingdom": "gb",
    "Australia": "au",
    "Canada": "ca",
    "Germany": "de",
    "France": "fr",
    "Italy": "it",
    "Japan": "jp",
    "China": "cn",
    "Brazil": "br",
    "Russia": "ru",
    "South Africa": "za",
    "United Arab Emirates": "ae",
    "Singapore": "sg"
}

# Optional: Domains for fallback
country_domains = {
    "in": ["ndtv.com", "timesofindia.indiatimes.com", "hindustantimes.com", "indianexpress.com"],
    "gb": ["bbc.co.uk", "theguardian.com", "independent.co.uk"],
    "us": ["cnn.com", "nytimes.com", "foxnews.com"],
}

# Streamlit App Title
st.title("📰 Smart News Aggregator")

# User selections
country_name = st.selectbox("🌍 Select Country", list(countries.keys()))
category = st.selectbox("📂 Select Main Category", list(categories.keys()))

# Subcategory only shown if not "All"
subcategory = None
if category != "All":
    subcategory = st.selectbox("🔖 Select Subcategory", categories[category])

# Fetch News Button
if st.button("Get News"):
    articles = []

    # Step 1: Fetch Top Headlines
    params_headlines = {
        "apiKey": API_KEY,
        "pageSize": 100
    }

    if countries[country_name]:  # Only include country if not All Countries
        params_headlines["country"] = countries[country_name]

    if category != "All":
        params_headlines["category"] = category.lower()

    response = requests.get(TOP_HEADLINES_URL, params=params_headlines)
    data = response.json()
    if data.get("status") == "ok":
        articles = data.get("articles", [])

    # Step 2: Fallback to Everything (sorted by publishedAt, filtered by subcategory)
    if not articles:
        st.info("Fetching recent news...")

        params_everything = {
            "language": "en",
            "sortBy": "publishedAt",  # newest articles first
            "apiKey": API_KEY,
            "pageSize": 100,
        }

        if category != "All" and subcategory:
            params_everything["qInTitle"] = subcategory  # Only titles containing subcategory
        elif countries[country_name]:  # Use domains only if specific country selected
            cc = countries[country_name]
            if cc in country_domains:
                params_everything["domains"] = ",".join(country_domains[cc])
        else:
            # All Countries + All category → fetch global news
            params_everything["q"] = "news"

        response = requests.get(EVERYTHING_URL, params=params_everything)
        data = response.json()
        articles = data.get("articles", [])

        # ✅ Safe post-fetch filtering
        if subcategory:
            articles = [
                a for a in articles
                if subcategory.lower() in (
                    ((a.get("title") or "") + (a.get("description") or "")).lower()
                )
            ]

    # Step 3: Display results
    if not articles:
        st.warning("No news found for the selected filters.")
    else:
        default_image = "https://via.placeholder.com/600x300?text=No+Image+Available"

        for article in articles:
            title = article.get("title") or "No Title"
            description = article.get("description") or "No Description"
            url = article.get("url") or ""
            image_url = article.get("urlToImage") or default_image

            st.subheader(title)
            st.write(f"**Category:** {category}" + (f" | **Subcategory:** {subcategory}" if subcategory else ""))
            st.write(description)
            st.image(image_url, use_column_width=True)

            # Simple summary
            summary = ". ".join(description.split(".")[:2]) + "." if description else "No summary available."
            st.write("### 📝 Summary")
            st.write(summary)

            if url:
                st.markdown(f"[Read Original Article]({url})")

            st.markdown("---")


