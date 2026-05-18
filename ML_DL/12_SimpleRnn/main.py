import numpy as np
import tensorflow as tf
from tensorflow.keras.datasets import imdb
from tensorflow.keras.preprocessing import sequence
from tensorflow.keras.models import load_model


#loading imdb dataset word index
word_index = imdb.get_word_index()
reverse_word_index = {value : key for key, value in word_index.items()}

#loading the pretrained model
model = load_model('simple_rnn_imdb.h5')

#Heloper function

#function to decode review
def decode_review(encoded_review):
    return " ".join([reverse_word_index.get(i-3, "?") for i in encoded_review])

#function for preprocess user input
def preprocess_text(text):
    words = text.lower().split()
    encoded_review = [word_index.get(word, 2) + 3 for word in words]
    padded_review = sequence.pad_sequences([encoded_review], maxlen=500)
    return padded_review


## Prediction fucntion
def preprocess_text(text):
    words = text.lower().split()
    encoded_review = [word_index.get(word, 2) + 3 for word in words if word]
    
    if not encoded_review:
        return None  # Invalid input, return None

    padded_review = sequence.pad_sequences([encoded_review], maxlen=500)
    return padded_review

import streamlit as st

st.title('IMDB Movie Review Sentiment Analysis')
st.write('Enter a movie review to clarify it as positive or negative')

#user input
user_input =  st.text_input('Movie Review')

if st.button("Classify"):
    preprocess_input = preprocess_text(user_input)

    if preprocess_input is None:
        st.warning("Invalid or empty review. Please enter a meaningful sentence.")
    else:
        prediction = model.predict(preprocess_input)
        sentiment = 'Positive' if prediction[0][0] > 0.5 else 'Negative'

        st.write(f'Sentiment : {sentiment}')
        st.write(f'Prediction Score : {prediction[0][0]:.4f}')
