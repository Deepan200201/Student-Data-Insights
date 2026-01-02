import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Student Insights Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data():
    file_path = 'Processed_Data.xlsx'
    try:
        df = pd.read_excel(file_path)
    except FileNotFoundError:
        st.error(f"File not found: {file_path}. Please ensure the data processing script has been run.")
        return None

    numeric_cols = ['% in 10th', '% in 12th', '% in Diploma', 'Age']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    return df

df = load_data()

if df is None:
    st.stop()

st.sidebar.header("Filters")

course_options = ['All'] + sorted(df['Course'].dropna().unique().tolist())
selected_course = st.sidebar.selectbox("Filter by Course", course_options)

if selected_course != 'All':
    branch_options = ['All'] + sorted(df[df['Course'] == selected_course]['Branch'].dropna().unique().tolist())
else:
    branch_options = ['All'] + sorted(df['Branch'].dropna().unique().tolist())
selected_branch = st.sidebar.selectbox("Filter by Branch", branch_options)

gender_options = ['All'] + sorted(df['Gender'].dropna().unique().tolist())
selected_gender = st.sidebar.selectbox("Filter by Gender", gender_options)

filtered_df = df.copy()

if selected_course != 'All':
    filtered_df = filtered_df[filtered_df['Course'] == selected_course]

if selected_branch != 'All':
    filtered_df = filtered_df[filtered_df['Branch'] == selected_branch]

if selected_gender != 'All':
    filtered_df = filtered_df[filtered_df['Gender'] == selected_gender]

st.title("🎓 Student Data Insights Dashboard")
st.markdown("Insights from Government Polytechnic Ghaziabad processed student data.")

st.header("Key Metrics")
col1, col2, col3, col4 = st.columns(4)

total_students = len(filtered_df)
avg_diploma = filtered_df['% in Diploma'].mean()
avg_10th = filtered_df['% in 10th'].mean()

top_preference = filtered_df['Preference After Graduation'].mode()[0] if not filtered_df['Preference After Graduation'].empty else "N/A"

col1.metric("Total Students", total_students)
col2.metric("Avg Diploma %", f"{avg_diploma:.2f}%" if pd.notna(avg_diploma) else "N/A")
col3.metric("Avg 10th %", f"{avg_10th:.2f}%" if pd.notna(avg_10th) else "N/A")
col4.metric("Top Preference", top_preference)

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Gender Distribution")
    if 'Gender' in filtered_df.columns and filtered_df['Gender'].notna().any():
        gender_counts = filtered_df['Gender'].value_counts().reset_index()
        gender_counts.columns = ['Gender', 'Count']
        fig_gender = px.pie(gender_counts, values='Count', names='Gender', hole=0.4, 
                            color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_gender, use_container_width=True)
    else:
        st.info("No Gender data available for current selection.")

with col2:
    st.subheader("Age Distribution")
    if 'Age' in filtered_df.columns and filtered_df['Age'].notna().any():
        fig_age = px.histogram(filtered_df, x='Age', nbins=20, 
                               color_discrete_sequence=['#636EFA'])
        fig_age.update_layout(bargap=0.1)
        st.plotly_chart(fig_age, use_container_width=True)
    else:
        st.info("No Age data available for current selection.")

st.markdown("---")

st.subheader("Academic Performance Analysis")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Performance Distribution (Box Plot)")
    st.markdown("Shows the spread of scores. Hover to see min, max, and median.")
    if 'Branch' in filtered_df.columns:

        academic_melted = filtered_df.melt(id_vars='Branch', 
                                         value_vars=['% in 10th', '% in 12th', '% in Diploma'],
                                         var_name='Metric', value_name='Percentage')

        fig_box = px.box(academic_melted, x='Branch', y='Percentage', color='Metric',
                         color_discrete_sequence=px.colors.qualitative.Prism)
        fig_box.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_box, use_container_width=True)

with col2:
    st.markdown("#### Average Scores by Branch")
    if 'Branch' in filtered_df.columns:
        academic_perf = filtered_df.groupby('Branch')[['% in 10th', '% in 12th', '% in Diploma']].mean().reset_index()
        academic_bar_melted = academic_perf.melt(id_vars='Branch', 
                                             value_vars=['% in 10th', '% in 12th', '% in Diploma'],
                                             var_name='Metric', value_name='Percentage')

        fig_bar = px.bar(academic_bar_melted, x='Branch', y='Percentage', color='Metric', barmode='group',
                         color_discrete_sequence=px.colors.qualitative.Safe)
        fig_bar.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("---")

st.subheader("Course & Branch Distribution")
st.markdown("Hierarchy: Course Type -> Branch -> Student Count")

if 'Course' in filtered_df.columns and 'Branch' in filtered_df.columns:

    treemap_data = filtered_df.groupby(['Course', 'Branch']).size().reset_index(name='Count')
    treemap_data['All'] = 'All Students' 

    fig_treemap = px.treemap(treemap_data, path=['All', 'Course', 'Branch'], values='Count',
                             color='Count', color_continuous_scale='Blues')
    st.plotly_chart(fig_treemap, use_container_width=True)

st.markdown("---")

st.subheader("Comparison: Diploma vs PGD")

if 'Course' in df.columns: 
    comp_df = df[df['Course'].isin(['Diploma', 'PGD'])]

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Average Diploma % by Course Type")
        avg_scores = comp_df.groupby('Course')['% in Diploma'].mean().reset_index()
        fig_comp_bar = px.bar(avg_scores, x='Course', y='% in Diploma', color='Course',
                              text_auto='.2f', color_discrete_map={'Diploma': '#EF553B', 'PGD': '#636EFA'})
        st.plotly_chart(fig_comp_bar, use_container_width=True)

    with col2:
        st.markdown("#### Career Preference Distribution Split")
        fig_sunburst = px.sunburst(comp_df, path=['Course', 'Preference After Graduation'], 
                                   color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_sunburst, use_container_width=True)

st.markdown("---")

st.subheader("Correlation Analysis")
col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("#### Correlation Heatmap")
    st.markdown("Relationships between 10th, 12th, and Diploma scores.")

    corr_cols = ['% in 10th', '% in 12th', '% in Diploma']
    corr_matrix = filtered_df[corr_cols].corr()

    fig_corr = px.imshow(corr_matrix, text_auto=True, aspect="auto", color_continuous_scale='RdBu_r')
    st.plotly_chart(fig_corr, use_container_width=True)

with col2:
    st.markdown("#### Diploma vs 10th Score Scatter")
    fig_scatter = px.scatter(filtered_df, x='% in 10th', y='% in Diploma', color='Branch', 
                             hover_data=['Name'], opacity=0.7)
    st.plotly_chart(fig_scatter, use_container_width=True)

st.markdown("---")

st.subheader("Career Preferences Details")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Overall Distribution")
    if 'Preference After Graduation' in filtered_df.columns:
        pref_counts = filtered_df['Preference After Graduation'].value_counts().reset_index()
        pref_counts.columns = ['Preference', 'Count']
        fig_pref = px.pie(pref_counts, values='Count', names='Preference', 
                          color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig_pref, use_container_width=True)

with col2:
    st.markdown("#### Preference by Branch")
    if 'Branch' in filtered_df.columns and 'Preference After Graduation' in filtered_df.columns:
        branch_pref = pd.crosstab(filtered_df['Branch'], filtered_df['Preference After Graduation'])
        branch_pref_reset = branch_pref.reset_index()
        branch_pref_melted = branch_pref_reset.melt(id_vars='Branch', var_name='Preference', value_name='Count')

        fig_branch_pref = px.bar(branch_pref_melted, x='Branch', y='Count', color='Preference', 

                                 color_discrete_sequence=px.colors.qualitative.Set3)
        fig_branch_pref.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_branch_pref, use_container_width=True)

st.markdown("---")
