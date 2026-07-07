import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import google.generativeai as genai

genai.configure(api_key=st.secrets["GEMINI_API_KEY"])

model = genai.GenerativeModel("gemini-2.5-flash")
st.set_page_config(
       page_title="AI Data Analyst Assistant",
           page_icon="📊",
               layout="wide"
               )
st.title("📊AI Data Analyst Assistant")

st.write("Upload your CSV or Excel file to begin analysis.")

uploaded_file = st.file_uploader(
        "Choose a CSV or Excel file",
                type=["csv", "xlsx"]
                )
if uploaded_file is not None:
    
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)

    else:
        df = pd.read_excel(uploaded_file)
    col1, col2, col3 = st.columns(3)

    col1.metric("📄 Total Rows", df.shape[0])
    col2.metric("📑 Total Columns", df.shape[1]) # pyright: ignore[reportUndefinedVariable]
    col3.metric("❌ Missing Values", df.isnull().sum().sum())

    st.subheader("📊 Dataset Information")
    st.write(f"Rows: {df.shape[0]}")
    st.write(f"Columns: {df.shape[1]}")

    st.subheader("Dataset Preview")
    st.dataframe(df)
    st.subheader("📈 Statistical Summary")
    st.dataframe(df.describe())
    st.subheader("📋 Column Names")

    for column in df.columns:
        st.write("•", column)
    st.subheader("❗ Missing Values")
    st.dataframe(df.isnull().sum())
    st.subheader("📊 Data Visualization")

    numeric_columns = df.select_dtypes(include=["number"]).columns
    category_columns = df.select_dtypes(include=["object"]).columns

    selected_column = st.selectbox(
        "Select a numeric column",
        numeric_columns
    )

    chart_type = st.radio(
        "Choose Chart Type",
        ["Bar Chart", "Line Chart", "Pie Chart", "Histogram"]
    )

    if chart_type == "Bar Chart":
        st.bar_chart(df[selected_column])

    elif chart_type == "Line Chart":
        st.line_chart(df[selected_column])

    elif chart_type == "Pie Chart":

        category_column = st.selectbox(
            "Select a category column",
            category_columns
        )

        pie_data = df[category_column].value_counts()

        fig, ax = plt.subplots(figsize=(6, 6))
        ax.pie(
            pie_data,
            labels=pie_data.index,
            autopct="%1.1f%%"
        )
        ax.set_title(category_column)

        st.pyplot(fig)

    else:
        fig, ax = plt.subplots()
        ax.hist(df[selected_column], bins=5)
        ax.set_title("Histogram")
        st.pyplot(fig)
    st.subheader("🤖 Ask AI About Your Dataset")

    user_question = st.text_area("Type your question here")
    if st.button("Analyze with AI"):
        question = user_question.lower()
        if "rows" in question:
            st.write(f"Total Rows: {df.shape[0]}")
        elif "columns" in question:
            st.write(f"Total Columns: {df.shape[1]}")
        elif "column names" in question:
            st.write(df.columns.tolist()) 
        elif "missing" in question:
            st.write(df.isnull().sum()) 
        elif "average rating" in question:
            st.write(f"Average Employee Rating: {df['Current Employee Rating'].mean():.2f}")
        elif "highest" in question and "rating" in question:
            st.write(f"Highest Employee Rating: {df['Current Employee Rating'].max()}") 
        elif "lowest" in question and "rating" in question:
            st.write(f"Lowest Employee Rating: {df['Current Employee Rating'].min()}")       
        elif "department" in question:
            st.write(df["DepartmentType"].value_counts()) 
        elif "state" in question:
            st.write(df["State"].value_counts()) 
        elif "status" in question:
            st.write(df["EmployeeStatus"].value_counts())  
        elif "gender" in question:
            st.write(df["GenderCode"].value_counts())
        else:
            dataset = df.head(20).to_string()
            prompt = f"""
                You are an AI Data Analyst.

                Answer ONLY using the uploaded dataset.
                Do NOT generate Python code.
                Give clear and direct answers.
                If the answer is not available in the dataset, say "The information is not available in the uploaded dataset."

                Total Rows: {df.shape[0]}

                Dataset:
                {dataset}

                Question:
                {user_question}
                """
            with st.spinner("⏳ AI is analyzing your dataset..."):
                response = model.generate_content(prompt)

            st.write(response.text)
            

            
            

    

