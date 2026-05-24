import os
import tensorflow as tf
from tensorflow.keras.models import load_model
import streamlit as st
import numpy as np
import pandas as pd
from datetime import datetime
import warnings
import matplotlib.pyplot as plt
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

warnings.filterwarnings("ignore", category=UserWarning)

# Load pre-trained model
model_path = 'C:\project\Dataset Full\data\imagee_classify.keras'
model = load_model(model_path)
data_categories = ['Mild', 'Moderate', 'Normal', 'Proliferative', 'Severe']

# Image dimensions for preprocessing
img_height, img_width = 180, 180

# Define the solutions dictionary for each category
solutions = {
    "Normal": [
        "Maintain a healthy lifestyle with regular check-ups and a balanced diet.",
        "Engage in regular physical activity to manage overall health.",
        "Monitor your blood sugar levels periodically to prevent diabetic complications.",
        "Ensure adequate sleep and reduce stress to maintain optimal health."
    ],
    "Mild": [
        "Monitor your blood sugar levels and consult an ophthalmologist for further evaluation.",
        "Maintain a controlled diet with low sugar intake.",
        "Ensure regular eye exams to track progression of diabetic retinopathy.",
        "Manage stress and avoid smoking, as these factors can worsen eye conditions."
    ],
    "Moderate": [
        "Adopt strict glycemic control and schedule regular eye exams with a specialist.",
        "Consider laser therapy or other medical interventions as suggested by an ophthalmologist.",
        "Follow a healthy diet and keep blood sugar levels within a target range.",
        "Work closely with your healthcare team to manage diabetes effectively."
    ],
    "Proliferative": [
        "Seek immediate medical attention for advanced treatment, such as laser therapy.",
        "You may need surgical interventions such as vitrectomy or retinal surgery.",
        "Control blood sugar and blood pressure to minimize further damage.",
        "Follow a strict medication regimen and attend regular follow-up appointments."
    ],
    "Severe": [
        "Consult a retina specialist for surgical options and follow strict medical guidance.",
        "Consider advanced therapies like anti-VEGF injections or retinal surgery.",
        "Strictly manage your diabetes through diet, exercise, and medications.",
        "Get regular eye exams to prevent further damage and monitor eye health."
    ]
}

# Function to send email with results
def send_email(patient_email, patient_name, predicted_category, solutions_text):
    sender_email = "diabeticretinopathy@gmail.com"
    sender_password = "Shelya@07"
    subject = "Diabetic Retinopathy Prediction Results"

    body = f"""
    Dear {patient_name},

    Your Diabetic Retinopathy Prediction: {predicted_category}

    Recommended Actions:
    {solutions_text}

    Please consult your doctor for further advice.
    """

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = patient_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, patient_email, msg.as_string())
        return True
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return False

# Session state to manage login and navigation
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "login"

# Login Page
if st.session_state.page == "login":
    st.title("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if username == "prakash" and password == "Shelya@10":
            st.session_state.logged_in = True
            st.session_state.page = "form"
            st.success("Login successful!")
        else:
            st.error("Invalid username or password.")

# Patient Form Page
if st.session_state.logged_in and st.session_state.page == "form":
    st.title("Patient Information and Diabetic Retinopathy Detection")

    user_name = st.text_input("Patient Name:")
    user_age = st.number_input("Patient Age:", min_value=1, max_value=120, step=1)
    user_mobile = st.text_input("Patient Mobile Number:")
    user_email = st.text_input("Patient Email Address:")
    uploaded_image = st.file_uploader("Upload Retinal Image", type=["jpg", "jpeg", "png"])

    if uploaded_image and st.button("Predict"):
        st.image(uploaded_image, caption="Uploaded Retinal Image", width=200)
        image = tf.keras.utils.load_img(uploaded_image, target_size=(img_height, img_width))
        img_array = tf.keras.utils.img_to_array(image)
        img_batch = tf.expand_dims(img_array, 0)
        predictions = model.predict(img_batch)
        predicted_category = data_categories[np.argmax(predictions[0])]

        st.write(f"Prediction: **{predicted_category}**")
        st.write("Recommended Actions:")
        solutions_text = "\n".join(solutions.get(predicted_category, []))
        for solution in solutions.get(predicted_category, []):
            st.write(f"- {solution}")

        results_folder = "C:/Project1/results"
        if not os.path.exists(results_folder):
            os.makedirs(results_folder)

        results_file = os.path.join(results_folder, "diabetic_retinopathy_results.xlsx")
        new_entry = {
            "Date": datetime.now().strftime("%Y-%m-%d"),
            "Time": datetime.now().strftime("%H:%M:%S"),
            "Patient Name": user_name,
            "Age": user_age,
            "Mobile Number": user_mobile,
            "Email": user_email,
            "Classification": predicted_category,
            "Solutions": solutions_text,
        }

        try:
            if os.path.exists(results_file):
                results_df = pd.read_excel(results_file, engine="openpyxl")
                results_df = pd.concat([results_df, pd.DataFrame([new_entry])], ignore_index=True)
            else:
                results_df = pd.DataFrame([new_entry])
            results_df.to_excel(results_file, index=False, engine="openpyxl")
            st.success("Results saved successfully!")
        except Exception as e:
            st.error(f"Error saving results: {e}")

        if send_email(user_email, user_name, predicted_category, solutions_text):
            st.success(f"Email sent successfully to {user_email}!")
        else:
            st.error("Failed to send email. Please check the email details.")

