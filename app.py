import streamlit as st
import pandas as pd

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Weekly Diet Planner",
    page_icon="🥗",
    layout="wide"
)

# ---------------- TITLE ----------------
st.title("🥗 AI-Based Weekly Diet & Exercise Recommendation System")

# ---------------- LOAD DATA ----------------
diet = pd.read_csv("diet_data.csv")

# ---------------- USER INPUT ----------------
with st.container():
    st.subheader("👤 Personal Details")

    col1, col2, col3 = st.columns(3)
    with col1:
        gender = st.radio("Gender", ["male", "female"])
        food_type = st.radio("Food Preference", ["veg", "non-veg", "vegan"])
    with col2:
        lifestyle = st.selectbox("Lifestyle", ["student", "regular", "athlete"])
        goal = st.selectbox("Goal", ["loss", "maintain", "gain"])
    with col3:
        age = st.number_input("Age", 10, 80)
        height = st.number_input("Height (cm)")
        weight = st.number_input("Weight (kg)")

# ---------------- BUTTON ----------------
if st.button("📅 Generate Weekly Plan"):

    # -------- BMI --------
    bmi = weight / ((height / 100) ** 2)

    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"

    # -------- SUMMARY --------
    st.markdown("### 📊 Health Summary")
    st.success(f"BMI: {round(bmi,2)} | Category: {category}")

    # -------- FILTER WITH FALLBACK --------
    weekly_plan = diet[
        (diet["bmi_category"] == category) &
        (diet["goal"] == goal) &
        (diet["food_type"] == food_type) &
        (diet["gender"] == gender) &
        (diet["lifestyle"] == lifestyle)
    ]

    if weekly_plan.empty:
        weekly_plan = diet[
            (diet["bmi_category"] == category) &
            (diet["goal"] == goal) &
            (diet["food_type"] == food_type)
        ]

    if weekly_plan.empty:
        weekly_plan = diet[
            (diet["bmi_category"] == category) &
            (diet["goal"] == goal)
        ]

    if weekly_plan.empty:
        weekly_plan = diet[diet["bmi_category"] == category]

    if weekly_plan.empty:
        st.error("No diet data available.")
    else:
        # -------- CLEAN WEEK (NO REPEATS) --------
        day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        weekly_plan = weekly_plan.drop_duplicates(subset=["day"])
        weekly_plan["day"] = pd.Categorical(
            weekly_plan["day"], categories=day_order, ordered=True
        )
        weekly_plan = weekly_plan.sort_values("day").head(7)

        st.markdown("## 🗓️ Monday to Sunday Diet & Exercise Plan")

        # -------- GRID USING STREAMLIT COLUMNS --------
        cols = st.columns(3)
        col_index = 0

        for _, row in weekly_plan.iterrows():
            with cols[col_index]:
                st.markdown(f"""
                ### 📅 {row['day']}
                🥣 **Breakfast ({row['breakfast_time']})**  
                {row['breakfast']} — *{row['breakfast_qty']}*

                🍛 **Lunch ({row['lunch_time']})**  
                {row['lunch']} — *{row['lunch_qty']}*

                🍲 **Dinner ({row['dinner_time']})**  
                {row['dinner']} — *{row['dinner_qty']}*

                🏃 **Exercise**  
                {row['exercise']} ({row['exercise_time']})
                """)
            col_index = (col_index + 1) % 3

        st.success("✅ Weekly personalized plan generated successfully")
