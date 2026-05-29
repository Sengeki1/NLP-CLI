import os
os.environ["TQDM_DISABLE"] = "1"

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from unicodedata import normalize as unicode_normalization
from pyrogram import Client, filters
from dotenv import load_dotenv
import pyttsx3
import asyncio
import json
import random
import sys
import time
import itertools
import threading
import random
from typing import Callable
import threading

load_dotenv() 
# stop_event = threading.Event()

hf_token = os.getenv('HF_TOKEN')
model_embedding = SentenceTransformer('all-MiniLM-L6-v2', token=hf_token)

# app_client = Client(
#     "my_bot",
#     api_id=int(os.getenv('API_ID')),
#     api_hash=os.getenv('API_HASH'),
#     phone_number=os.getenv('PHONE_NUMBER')
# )
# chat_link = 'https://t.me/+IEyYNpGDOFMwOGM8'

engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Speed of speech
engine.setProperty('volume', 1.0) # Volume (0.0 to 1.0)

fallback_answers = [
    "I didn't understand that.",
    "Can you rephrase?",
    "I'm not sure what you mean."
]