
import streamlit as st
import pandas as pd
import numpy as np
import joblib

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Machine Learning Prediction App",
    page_icon="🤖",
    layout="wide"
)

# =====================================
# LOAD MODEL
# =====================================
def calulate_customer_score(customer_id):
    frequency_score=0
    monetory_score=0
    import main
    frequency=main.model_df[main.model_df['customer_id']==customer_id].shape[0]
    if frequency<=2:
        frequency_score=1
    elif frequency==3:
        frequency_score=2
    elif  frequency==4:
        frequency_score=3
    else:
        frequency_score=4
    monetory=main.model_df[main.model_df['customer_id']==customer_id]['Monetary'].mean()
    if monetory<=333.47:
        monetory_score=1
    elif monetory<=459.58:
        monetory_score=2
    elif monetory<=625:
        monetory_score=3
    else:
        monetory_score=4
    customer_score=frequency_score+monetory_score

    return customer_score 
 


@st.cache_resource
def load_model():
    return joblib.load("quick_ml_model.pkl")

model = load_model()

# =====================================
# APPLICATION TITLE
# =====================================

st.title("🤖 Cutomer type Prediction Prediction System")

st.write(
    "Enter the input features below to generate predictions "
    "using the trained Machine Learning model."
)

st.divider()

# =====================================
# USER INPUT
# Modify these features according to your dataset
# =====================================
# Frequency	total_amount	Frequency_Score	Monetary_Score	Customer_Score	
st.sidebar.header("Input Features")

customer_id = st.sidebar.number_input(
    "Give the customer ID",
    value=25.0
)



# feature_1 = st.sidebar.number_input(
#     "Frequency",
#     value=25.0
# )

# feature_2 = st.sidebar.number_input(
#     "total_amount",
#     value=50000.0
# )

# feature_3 = st.sidebar.number_input(
#     "Frequency_Score",
#     value=3.0
# )

# feature_4 = st.sidebar.number_input(
#     "Monetary_Score",
#     value=25.0
# )

# feature_5 = st.sidebar.number_input(
#     "Customer_Score",
#     value=25.0
# )

# =====================================
# PREDICTION
# =====================================

if st.button("Predict", type="primary"):
    customer_score=calulate_customer_score(customer_id)

    # input_data = pd.DataFrame(
    #     [[feature_1, feature_2, feature_3,feature_4,feature_5]],
    #     columns=["Frequency", "total_amount", "Frequency_Score","Monetary_Score","Customer_Score"]
    # )

    prediction = model.predict([[customer_score]])

    st.subheader("Prediction Result")
    if prediction[0] ==0:
        st.success(f"Predicted Output: Gold Customer")
    elif prediction[0] ==1:
        st.success(f"Predicted Output: Platinum Customer")
    elif prediction[0] ==2:
        st.success(f"Predicted Output: Silver Customer")
    else:
        st.success(f"Predicted Output: Simple Customer")
#     # Classification probability
#     if hasattr(model, "predict_proba"):

#         probabilities = model.predict_proba(input_data)[0]

#         classes = model.classes_

#         probability_df = pd.DataFrame({
#             "Class": classes,
#             "Probability": probabilities
#         })

#         st.subheader("Prediction Probabilities")

#         st.bar_chart(
#             probability_df.set_index("Class")
#         )

#         st.dataframe(
#             probability_df,
#             use_container_width=True
#         )

# # =====================================
# # FOOTER
# # =====================================

# st.divider()

# st.caption(
#     "Developed using Python, Scikit-learn, Joblib and Streamlit"
# )
