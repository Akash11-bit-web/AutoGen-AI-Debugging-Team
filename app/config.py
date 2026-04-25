from dotenv import load_dotenv
import os

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

config_list = [
    {
        "model": "llama-3.3-70b-versatile",
        "api_key": GROQ_API_KEY,
        "base_url": "https://api.groq.com/openai/v1",
        "api_type": "openai",
    }
]

llm_config = {
    "config_list": config_list,
    "temperature": 0.1,  # low temp = more precise, less creative. Good for debugging
    "cache_seed": None,  # disable caching so every run is fresh
}