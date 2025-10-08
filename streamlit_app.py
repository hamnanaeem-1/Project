import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Set page configuration
st.set_page_config(
    page_title="Education vs Salary Analysis",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2e86ab;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def load_and_preprocess_data():
    """Load and preprocess the survey data"""
    try:
        # Load the data
        df = pd.read_csv("https://survey.stackoverflow.co/datasets/stack-overflow-developer-survey-2024.zip")

        # Create a copy for manipulation
        data = df.copy()

        # Basic preprocessing
        # Filter relevant columns
        education_data = data[['EdLevel', 'Country', 'ConvertedCompYearly']].copy()

        # Remove rows with missing values in key columns
        education_data = education_data.dropna(subset=['EdLevel', 'ConvertedCompYearly'])

        # Clean education levels - handle missing values and standardize
        education_data['EdLevel'] = education_data['EdLevel'].fillna('Not specified')

        # Clean salary data - remove extreme outliers
        Q1 = education_data['ConvertedCompYearly'].quantile(0.25)
        Q3 = education_data['ConvertedCompYearly'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        education_data = education_data[
            (education_data['ConvertedCompYearly'] >= lower_bound) &
            (education_data['ConvertedCompYearly'] <= upper_bound)
        ]

        # Group countries with few responses into 'Other'
        country_counts = education_data['Country'].value_counts()
        countries_to_keep = country_counts[country_counts >= 50].index
        education_data['Country'] = education_data['Country'].apply(
            lambda x: x if x in countries_to_keep else 'Other'
        )

        return education_data

    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

def create_education_hierarchy():
    """Create a hierarchy for education levels"""
    education_order = {
        'Primary/elementary school': 1,
        'Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)': 2,
        'Some college/university study without earning a degree': 3,
        'Associate degree (A.A., A.S., etc.)': 4,
        'Bachelor’s degree (B.A., B.S., B.Eng., etc.)': 5,
        'Master’s degree (M.A., M.S., M.Eng., MBA, etc.)': 6,
        'Professional degree (JD, MD, Ph.D, Ed.D, etc.)': 7,
        'Something else': 8,
        'Not specified': 9,
        'not filled': 10
    }
    return education_order

def main():
    # Header
    st.markdown('<div class="main-header">🎓 Education Level vs Salary Analysis</div>',
                unsafe_allow_html=True)
    st.markdown("Explore how different education levels affect developer salaries across countries")

    # Load data
    with st.spinner('Loading and preprocessing data...'):
        data = load_and_preprocess_data()

    if data is None:
        st.error("Failed to load data. Please check the data file path.")
        return

    # Sidebar
    st.sidebar.title("Filters")

    # Country filter
    countries = sorted(data['Country'].unique())
    selected_countries = st.sidebar.multiselect(
        "Select Countries:",
        countries,
        default=['United States of America', 'United Kingdom', 'Germany', 'India', 'Canada']
        if 'United States of America' in countries else countries[:5]
    )

    # Education level filter
    education_order = create_education_hierarchy()
    education_levels = sorted(data['EdLevel'].unique(),
                            key=lambda x: education_order.get(x, 999))
    selected_education = st.sidebar.multiselect(
        "Select Education Levels:",
        education_levels,
        default=education_levels
    )

    # Salary range filter
    min_salary = int(data['ConvertedCompYearly'].min())
    max_salary = int(data['ConvertedCompYearly'].max())
    salary_range = st.sidebar.slider(
        "Salary Range (USD):",
        min_value=min_salary,
        max_value=max_salary,
        value=(min_salary, max_salary)
    )

    # Apply filters
    filtered_data = data[
        (data['Country'].isin(selected_countries)) &
        (data['EdLevel'].isin(selected_education)) &
        (data['ConvertedCompYearly'] >= salary_range[0]) &
        (data['ConvertedCompYearly'] <= salary_range[1])
    ]

    # Main content
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Respondents", f"{len(filtered_data):,}")

    with col2:
        avg_salary = filtered_data['ConvertedCompYearly'].mean()
        st.metric("Average Salary", f"${avg_salary:,.0f}")

    with col3:
        unique_countries = filtered_data['Country'].nunique()
        st.metric("Countries Represented", unique_countries)

    # Visualization section
    st.markdown('<div class="section-header">📊 Salary Distribution by Education Level</div>',
                unsafe_allow_html=True)

    # Plot 1: Box plot of salaries by education level
    col1, col2 = st.columns(2)

    with col1:
        # Order education levels
        education_order = create_education_hierarchy()
        filtered_data['Education_Order'] = filtered_data['EdLevel'].map(education_order)
        filtered_data = filtered_data.sort_values('Education_Order')

        fig1 = px.box(
            filtered_data,
            x='EdLevel',
            y='ConvertedCompYearly',
            title='Salary Distribution by Education Level',
            labels={'EdLevel': 'Education Level', 'ConvertedCompYearly': 'Annual Salary (USD)'}
        )
        fig1.update_layout(
            xaxis_tickangle=-45,
            height=500,
            showlegend=False
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        # Average salary by education level
        avg_salary_by_ed = filtered_data.groupby('EdLevel')['ConvertedCompYearly'].agg(['mean', 'count']).reset_index()
        avg_salary_by_ed = avg_salary_by_ed.sort_values('mean', ascending=False)

        fig2 = px.bar(
            avg_salary_by_ed,
            x='EdLevel',
            y='mean',
            title='Average Salary by Education Level',
            labels={'EdLevel': 'Education Level', 'mean': 'Average Annual Salary (USD)'},
            text='mean'
        )
        fig2.update_traces(
            texttemplate='$%{text:,.0f}',
            textposition='outside'
        )
        fig2.update_layout(
            xaxis_tickangle=-45,
            height=500,
            showlegend=False
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Country comparison
    st.markdown('<div class="section-header">🌍 Cross-Country Comparison</div>',
                unsafe_allow_html=True)

    # Top countries by average salary
    country_analysis = filtered_data.groupby('Country').agg({
        'ConvertedCompYearly': ['mean', 'median', 'count']
    }).round(2)
    country_analysis.columns = ['Average Salary', 'Median Salary', 'Respondent Count']
    country_analysis = country_analysis.sort_values('Average Salary', ascending=False)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top Countries by Average Salary")
        top_countries = country_analysis.head(10)

        fig3 = px.bar(
            top_countries.reset_index(),
            x='Country',
            y='Average Salary',
            title='Top 10 Countries by Average Salary',
            text='Average Salary'
        )
        fig3.update_traces(
            texttemplate='$%{text:,.0f}',
            textposition='outside'
        )
        fig3.update_layout(
            xaxis_tickangle=-45,
            height=400
        )
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.subheader("Education Level Distribution by Country")

        # Create a heatmap of education levels across countries
        education_country = pd.crosstab(
            filtered_data['Country'],
            filtered_data['EdLevel'],
            normalize='index'
        ) * 100

        fig4 = px.imshow(
            education_country,
            title='Education Level Distribution by Country (%)',
            aspect='auto',
            color_continuous_scale='Blues'
        )
        fig4.update_layout(height=400)
        st.plotly_chart(fig4, use_container_width=True)

    # Interactive comparison
    st.markdown('<div class="section-header">🔍 Interactive Country Comparison</div>',
                unsafe_allow_html=True)

    # Select countries for detailed comparison
    comp_countries = st.multiselect(
        "Select countries for detailed comparison:",
        selected_countries,
        default=selected_countries[:3] if len(selected_countries) >= 3 else selected_countries
    )

    if comp_countries:
        comp_data = filtered_data[filtered_data['Country'].isin(comp_countries)]

        # Create faceted plot
        fig5 = px.box(
            comp_data,
            x='EdLevel',
            y='ConvertedCompYearly',
            color='Country',
            title='Salary Distribution by Education Level and Country',
            labels={'EdLevel': 'Education Level', 'ConvertedCompYearly': 'Annual Salary (USD)'},
            facet_col='Country',
            facet_col_wrap=2
        )
        fig5.update_layout(
            xaxis_tickangle=-45,
            height=600
        )
        st.plotly_chart(fig5, use_container_width=True)

    # Data table
    st.markdown('<div class="section-header">📋 Detailed Data</div>',
                unsafe_allow_html=True)

    with st.expander("View Detailed Data Table"):
        display_data = filtered_data[['EdLevel', 'Country', 'ConvertedCompYearly']].copy()
        display_data = display_data.rename(columns={
            'EdLevel': 'Education Level',
            'ConvertedCompYearly': 'Annual Salary (USD)'
        })
        display_data['Annual Salary (USD)'] = display_data['Annual Salary (USD)'].apply(
            lambda x: f"${x:,.0f}"
        )
        st.dataframe(display_data, use_container_width=True)

        # Download button
        csv = filtered_data.to_csv(index=False)
        st.download_button(
            label="Download filtered data as CSV",
            data=csv,
            file_name="education_salary_data.csv",
            mime="text/csv"
        )

    # Insights section
    st.markdown('<div class="section-header">💡 Key Insights</div>',
                unsafe_allow_html=True)

    insights_col1, insights_col2 = st.columns(2)

    with insights_col1:
        st.subheader("Education Impact")
        # Calculate salary premium for higher education
        if len(filtered_data) > 0:
            bachelor_avg = filtered_data[
                filtered_data['EdLevel'] == 'Bachelor’s degree (B.A., B.S., B.Eng., etc.)'
            ]['ConvertedCompYearly'].mean()

            masters_avg = filtered_data[
                filtered_data['EdLevel'] == 'Master’s degree (M.A., M.S., M.Eng., MBA, etc.)'
            ]['ConvertedCompYearly'].mean()

            phd_avg = filtered_data[
                filtered_data['EdLevel'] == 'Professional degree (JD, MD, Ph.D, Ed.D, etc.)'
            ]['ConvertedCompYearly'].mean()

            if not np.isnan(bachelor_avg) and not np.isnan(masters_avg) and bachelor_avg > 0:
                masters_premium = ((masters_avg - bachelor_avg) / bachelor_avg) * 100
                st.metric("Master's vs Bachelor's Premium", f"{masters_premium:.1f}%")

            if not np.isnan(bachelor_avg) and not np.isnan(phd_avg) and bachelor_avg > 0:
                phd_premium = ((phd_avg - bachelor_avg) / bachelor_avg) * 100
                st.metric("PhD vs Bachelor's Premium", f"{phd_premium:.1f}%")

    with insights_col2:
        st.subheader("Regional Patterns")
        # Show which countries value education most
        if len(filtered_data) > 0:
            # Calculate education premium by country
            country_ed_premium = []
            for country in comp_countries[:5]:  # Top 5 selected countries
                country_data = filtered_data[filtered_data['Country'] == country]
                if len(country_data) > 10:  # Ensure sufficient data
                    bachelor_avg_country = country_data[
                        country_data['EdLevel'] == 'Bachelor’s degree (B.A., B.S., B.Eng., etc.)'
                    ]['ConvertedCompYearly'].mean()

                    masters_avg_country = country_data[
                        country_data['EdLevel'] == 'Master’s degree (M.A., M.S., M.Eng., MBA, etc.)'
                    ]['ConvertedCompYearly'].mean()

                    if not np.isnan(bachelor_avg_country) and not np.isnan(masters_avg_country) and bachelor_avg_country > 0:
                        premium = ((masters_avg_country - bachelor_avg_country) / bachelor_avg_country) * 100
                        country_ed_premium.append((country, premium))

            if country_ed_premium:
                premium_df = pd.DataFrame(country_ed_premium, columns=['Country', 'Education Premium (%)'])
                premium_df = premium_df.sort_values('Education Premium (%)', ascending=False)
                st.dataframe(premium_df, use_container_width=True)

if __name__ == "__main__":
    main()
