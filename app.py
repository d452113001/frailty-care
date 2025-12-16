import streamlit as st

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Frailty Care BD", page_icon="🏥", layout="centered")

# --- LOGIC ENGINE ---
def calculate_diagnosis(gender, weight_loss, exhaustion, activity,
                        slow_gait, grip_proxy, 
                        bal_simple, walk_simple, chair_simple, 
                        cc_cm):
    
    # 1. Fried Phenotype
    fried_score = 0
    if 'Yes' in weight_loss: fried_score += 1
    if 'Yes' in exhaustion: fried_score += 1
    if 'Yes' in activity: fried_score += 1 
    if 'Yes' in slow_gait: fried_score += 1
    if 'Yes' in grip_proxy: fried_score += 1 

    if fried_score == 0:
        fried_stat = "Robust (সুস্থ)"
        fried_color = "green"
    elif 1 <= fried_score <= 2:
        fried_stat = "Pre-Frail (ঝুঁকি আছে)"
        fried_color = "orange"
    else:
        fried_stat = "Frail (দুর্বল/অসুস্থ)"
        fried_color = "red"

    # 2. SPPB
    mob_issues = []
    if 'No' in bal_simple: mob_issues.append("Balance (ভারসাম্য)")
    if 'No' in walk_simple: mob_issues.append("Walking (হাঁটা)")
    if 'No' in chair_simple: mob_issues.append("Leg Strength (পায়ের শক্তি)")
    
    if len(mob_issues) > 0:
        sppb_stat = "Low Mobility (চলাচলে সমস্যা)"
        sppb_color = "red"
    else:
        sppb_stat = "Good Mobility (স্বাভাবিক)"
        sppb_color = "green"

    # 3. Calf Circumference
    is_sarcopenic = False
    if 'Male' in gender and cc_cm < 34.0:
        is_sarcopenic = True
    elif 'Female' in gender and cc_cm < 33.0:
        is_sarcopenic = True

    return fried_score, fried_stat, fried_color, sppb_stat, sppb_color, mob_issues, is_sarcopenic

# --- THE APP INTERFACE ---

st.title("🏥 Frailty Care Bangladesh")
st.write("A simple tool for health assessment. (স্বাস্থ্য পরীক্ষার সহজ মাধ্যম)")
st.markdown("---")

# 1. Measurements
st.header("Step 1: Measurements (পরিমাপ)")

col1, col2 = st.columns(2)
with col1:
    gender = st.selectbox("👤 Gender / লিঙ্গ", ['Male (পুরুষ)', 'Female (মহিলা)'])
with col2:
    cc_cm = st.number_input("📏 Calf Size / পায়ের পেশী (cm)", value=30.0, step=0.1)
    st.caption("[🎥 Watch Video: How to measure](https://www.youtube.com/watch?v=gvoup1k6P4w)")

# 2. Fried Questions
st.header("Step 2: Questions (প্রশ্ন)")

w_loss = st.selectbox("📉 Lost weight >5kg in last year? (গত ১ বছরে ৫ কেজির বেশি ওজন কমেছে?)", ['No (না)', 'Yes (হ্যাঁ)'])
exhaust = st.selectbox("😫 Feel tired/low energy most days? (প্রায়ই খুব ক্লান্ত লাগে?)", ['No (না)', 'Yes (হ্যাঁ)'])
active = st.selectbox("🛋️ Lazy/Sedentary? (সারাদিন কি শুয়ে-বসে থাকেন?)", ['No (না)', 'Yes (হ্যাঁ)'])
gait = st.selectbox("🐢 Walk slower than others? (অন্যদের চেয়ে আস্তে হাঁটেন?)", ['No (না)', 'Yes (হ্যাঁ)'])
grip = st.selectbox("👕 Hard to wring cloth? (কাপড় চিপতে কষ্ট হয়?)", ['No (না)', 'Yes (হ্যাঁ)'])

# 3. SPPB Tests
st.header("Step 3: Can you do this? (চেষ্টা করুন)")

st.write("🔹 **Balance Test (ভারসাম্য পরীক্ষা)**")
bal = st.radio("Can you stand for 10 seconds without help? (১০ সেকেন্ড দাঁড়িয়ে থাকতে পারেন?)", ['Yes (হ্যাঁ)', 'No (না)'], horizontal=True)
st.caption("[🎥 Watch Video: Balance Test](https://www.youtube.com/shorts/F3tYhTA_97g)")

st.write("🔹 **Walking Test (হাঁটা পরীক্ষা)**")
walk = st.radio("Can you walk 7 meters easily? (৭ মিটার কি সহজে হাঁটতে পারেন?)", ['Yes (হ্যাঁ)', 'No (না)'], horizontal=True)

st.write("🔹 **Chair Stand Test (চেয়ার থেকে ওঠা)**")
chair = st.radio("Can you stand up from a chair without hands? (হাত না লাগিয়ে চেয়ার থেকে উঠতে পারেন?)", ['Yes (হ্যাঁ)', 'No (না)'], horizontal=True)
st.caption("[🎥 Watch Video: Chair Stand Test](https://www.youtube.com/watch?v=O1BXw0abQLs&t=6s)")

st.markdown("---")

# --- REPORT BUTTON ---
if st.button("📋 Check Health Result (ফলাফল দেখুন)", type="primary"):
    
    # Run Calculation
    f_score, f_stat, f_color, s_stat, s_color, mob_issues, is_sarcopenic = calculate_diagnosis(
        gender, w_loss, exhaust, active, gait, grip, bal, walk, chair, cc_cm
    )

    # Display Results
    st.success("✅ Assessment Complete! (পরীক্ষা সম্পন্ন)")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Frailty Score", f"{f_score}/5")
        st.markdown(f"**Status:** :{f_color}[{f_stat}]")
    with col_b:
        st.metric("Muscle Status", "Low" if is_sarcopenic else "Normal")
        st.markdown(f"**Mobility:** :{s_color}[{s_stat}]")

    st.subheader("🩺 Doctor's Advice (পরামর্শ)")
    
    if is_sarcopenic:
        st.error("🍗 **Eat Protein (খাবার):** Eat more fish, chicken, eggs, or lentils (daal). (বেশি করে মাছ, মাংস, ডিম বা ডাল খেতে হবে)")
    
    if 'Yes' in grip:
        st.warning("👐 **Hand Strength (হাতের ব্যায়াম):** Squeeze a soft ball 10 times a day. (হাতের মুঠো শক্ত করার জন্য বল চাপতে হবে)")
        
    if mob_issues:
        st.error(f"⚠️ **Movement Issues (সমস্যা):** {', '.join(mob_issues)}")
        if 'Balance (ভারসাম্য)' in mob_issues:
             st.info("⚖️ **Balance:** Stand on one leg while holding a chair. (চেয়ার ধরে এক পায়ে দাঁড়ানোর চেষ্টা করুন)")
        if 'Leg Strength (পায়ের শক্তি)' in mob_issues:
             st.info("🪑 **Legs:** Sit and stand from a chair 5 times daily. (প্রতিদিন সকালে ৫ বার চেয়ারে বসা এবং ওঠার প্র্যাকটিস করুন)")

    if f_score == 0 and not is_sarcopenic and not mob_issues:
        st.balloons()
        st.success("🌟 **Excellent (চমৎকার):** You are healthy! Keep it up. (আপনি সম্পূর্ণ সুস্থ)")
