import streamlit as st
import numpy as np
import tensorflow as tf
from sklearn.preprocessing import StandardScaler, LabelEncoder, OneHotEncoder
import pandas as pd
import pickle

# Load model
model = tf.keras.models.load_model('regression_model.h5')

# Load encoders and scaler with correct variable names
with open('label_encoder_gender.pkl', 'rb') as file:
    label_encoder_gender = pickle.load(file)

with open('one_hot_encoder_geo.pkl', 'rb') as file:
    onehot_encoder_geo = pickle.load(file)

with open('scaler.pkl', 'rb') as file:
    scaler = pickle.load(file)

st.title('Estimated Salary Prediction')

# User inputs using selectboxes to avoid invalid input
geography = st.selectbox('Geography', onehot_encoder_geo.categories_[0].tolist())
gender = st.selectbox('Gender', label_encoder_gender.classes_.tolist())
age = st.slider('Age', 18, 92)
balance = st.number_input('Balance')
credit_score = st.number_input('Credit Score')
# estimated_salary = st.number_input('Estimated Salary')
exited = st.selectbox('Exited', [0,1])
tenure = st.slider('Tenure', 0, 10)
num_of_products = st.slider('Number of Products', 1, 4)
has_cr_card = st.selectbox('Has Credit Card', [0, 1])
is_active_member = st.selectbox('Is Active Member', [0, 1])

# Only make prediction if required fields are filled
if st.button("Predict Salary"):
    try:
        # Encode gender
        gender_encoded = label_encoder_gender.transform([gender])[0]

        # One-hot encode geography
        geo_encoded = onehot_encoder_geo.transform([[geography]]).toarray()
        geo_encoded_df = pd.DataFrame(
            geo_encoded,
            columns=onehot_encoder_geo.get_feature_names_out(['Geography'])
        )

        # Prepare main input data
        input_data = pd.DataFrame({
            'CreditScore': [credit_score],
            'Gender': [gender_encoded],
            'Age': [age],
            'Tenure': [tenure],
            'Balance': [balance],
            'NumOfProducts': [num_of_products],
            'HasCrCard': [has_cr_card],
            'IsActiveMember': [is_active_member],
            'Exited' : [exited]
        })

        # Combine with encoded geography
        input_data = pd.concat([input_data.reset_index(drop=True), geo_encoded_df], axis=1)

        # Scale data
        input_data_scaled = scaler.transform(input_data)

        # Make prediction

        prediction = model.predict(input_data_scaled)
        prediction_proba = prediction[0][0]

        st.write(f'Predicted Salary: **{prediction_proba:.2f}**')

        # if prediction_proba > 0.5:
        #     st.error('⚠️ The customer is likely to churn.')
        # else:
        #     st.success('✅ The customer is not likely to churn.')

    except Exception as e:
        st.error(f"An error occurred: {e}")
  