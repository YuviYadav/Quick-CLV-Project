import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import joblib
import datetime
# from pathlib import Path

# BASE_DIR = Path(__file__).resolve().parent

# DATA_PATH = BASE_DIR/ "Data" / "order.csv"

# df= pd.read_csv(DATA_PATH)

df = pd.read_csv("Data/orders.csv")




df['order_date'] = pd.to_datetime(df['order_date'])
df['date'] = df['order_date'].dt.date
un_cust = pd.DataFrame({'customer_id': df['customer_id'].unique()})
cust_rep= df.groupby('customer_id').agg({'order_id':'count'}).sort_values(by='order_id',ascending=True).query('order_id>1').reset_index().rename(columns={'order_id':'order_count'})
df_rep = df[df['customer_id'].isin(cust_rep['customer_id'])]
end_date = df['date'].max()
start_date = (pd.to_datetime(end_date) - pd.DateOffset(months=6)).date()
df_rep = df[(df['date'] >= start_date)]
model_df = df_rep.groupby('customer_id').agg(Frequency=('order_id', 'count'),
                                  Monetary=('total_amount','mean')).reset_index()
# Score ke numbers define karein (1 = Lowest, 4 = Highest)
scores = [1, 2, 3, 4]

# 1. Frequency Score (1 = 1 order, 2 = 2 orders, 3 = 3 orders, 4 = 4+ orders)
freq_bins = [0, 1, 2, 3, model_df['Frequency'].max()]
model_df['F_Score'] = pd.cut(model_df['Frequency'], bins=freq_bins, labels=scores).astype(int)

# 2. Monetary Score (Quartiles ke base par 1 se 4 tak score)
model_df['M_Score'] = pd.qcut(model_df['Monetary'], q=4, labels=scores).astype(int)

# Total FM Score (Minimum = 2, Maximum = 8)
model_df['FM_Score'] = model_df['F_Score'] + model_df['M_Score']  

# 3. Remark / Tier add karein (Bronze, Silver, Gold, Platinum)
# Score range: 2-3 (Bronze), 4-5 (Silver), 6-7 (Gold), 8 (Platinum)
remark_bins = [1, 3, 5, 7, 8]
remark_labels = ['Bronze', 'Silver', 'Gold', 'Platinum']

model_df['Remark'] = pd.cut(model_df['FM_Score'], bins=remark_bins, labels=remark_labels)

#model_df=model_df.drop('customer_id',axis=1)
le=LabelEncoder()
model_df['Customer_Type']=le.fit_transform(model_df['Remark'])
X=pd.DataFrame({'FM_Score':model_df.iloc[:,4]})
y=model_df.iloc[:,5]
dt=DecisionTreeClassifier()
dt.fit(X,y)
# Save model
joblib.dump(dt, 'quick_ml_model.pkl')

print("Model saved successfully!")