import pandas as pd
import streamlit as st
import plotly.express as px

# Charger le dataset
df = pd.read_csv("dataset_news.csv")

st.title("Dashboard News Maladies Animales")

# ✅ Statistiques globales
st.subheader("Statistiques globales")
st.write(f"Nombre total de news : {len(df)}")
st.write(f"Nombre total de mots : {df['nb_mots'].sum()}")
st.write(f"Nombre total de caractères : {df['nb_caracteres'].sum()}")

# ✅ Histogramme du nombre de news par langue
st.subheader("Nombre de news par langue")
fig_langue = px.histogram(df, x="langue")
st.plotly_chart(fig_langue)

# ✅ Histogramme du nombre de news par source
st.subheader("Nombre de news par source")
fig_source = px.histogram(df, x="source")
st.plotly_chart(fig_source)

# ✅ Histogramme du nombre de news par lieu
st.subheader("Nombre de news par lieu")
fig_lieu = px.histogram(df, x="lieu")
st.plotly_chart(fig_lieu)

# ✅ Évolution des news dans le temps
st.subheader("Évolution des news dans le temps")
df['date_publication'] = pd.to_datetime(df['date_publication'], format='%d-%m-%Y', errors='coerce')
df_time = df.groupby('date_publication').size().reset_index(name='nb_news')
fig_time = px.line(df_time, x='date_publication', y='nb_news', markers=True)
st.plotly_chart(fig_time)

# ✅ Tableau des news
st.subheader("Détails des news")
st.dataframe(df)
