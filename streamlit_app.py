import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import requests
import zipfile
from io import BytesIO
import warnings
warnings.filterwarnings("ignore")

# --- Top nav to teammates' apps ---
c1, c2, c3 = st.columns(3)
with c1:
    st.link_button("Soye", "https://huggingface.co/spaces/soysouce/M1_exam")
with c2:
    st.link_button("Mahesh", "https://example.com/mahesh") 
with c3:
    st.link_button("Tian", "https://www.canva.com/design/DAG1MBF-wU0/8rWZE_GCqcqBnNCoEECpGw/edit?utm_content=DAG1MBF-wU0&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton")    
    
# Set up the page
st.set_page_config(page_title="Education vs Salary Analysis", layout="wide")

# Title and description
st.title("📊 Education Level vs Salary Analysis")
st.markdown("""
Explore how different education levels impact salaries across countries using Stack Overflow Developer Survey 2024 data.
""")

@st.cache_data
def load_data():
    try:
        import requests
        import zipfile
        from io import BytesIO
        import pandas as pd

        url = "https://survey.stackoverflow.co/datasets/stack-overflow-developer-survey-2024.zip"
        resp = requests.get(url)
        resp.raise_for_status()

        with zipfile.ZipFile(BytesIO(resp.content)) as z:
            # Read the main CSV file
            with z.open('survey_results_public.csv') as f:
                df = pd.read_csv(f)

        # Data preprocessing for the analysis
        analysis_df = df[['EdLevel', 'Country', 'ConvertedCompYearly']].copy()
        
        # Clean the data
        analysis_df = analysis_df.dropna(subset=['EdLevel', 'Country', 'ConvertedCompYearly'])
        analysis_df = analysis_df[analysis_df['ConvertedCompYearly'] > 0]
        
        # Clean education levels
        education_mapping = {
            'Bachelor’s degree (B.A., B.S., B.Eng., etc.)': "Bachelor's degree",
            'Master’s degree (M.A., M.S., M.Eng., MBA, etc.)': "Master's degree",
            'Professional degree (JD, MD, Ph.D, Ed.D, etc.)': "Professional degree",
            'Associate degree (A.A., A.S., etc.)': "Associate degree",
            'Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)': "Secondary school",
            'Primary/elementary school': "Primary school",
            'Some college/university study without earning a degree': "Some college",
            'Something else': "Other"
        }
        
        analysis_df['EdLevel'] = analysis_df['EdLevel'].map(education_mapping)
        analysis_df = analysis_df.dropna(subset=['EdLevel'])
        
        # Remove extreme outliers (top 1%)
        salary_threshold = analysis_df['ConvertedCompYearly'].quantile(0.99)
        analysis_df = analysis_df[analysis_df['ConvertedCompYearly'] <= salary_threshold]
        
        return analysis_df
        
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()  # Return empty DataFrame on error

        # Data preprocessing for the analysis
        analysis_df = df[['EdLevel', 'Country', 'ConvertedCompYearly']].copy()
        
        # Clean the data
        analysis_df = analysis_df.dropna(subset=['EdLevel', 'Country', 'ConvertedCompYearly'])
        analysis_df = analysis_df[analysis_df['ConvertedCompYearly'] > 0]
        
        # Clean education levels
        education_mapping = {
            'Bachelor’s degree (B.A., B.S., B.Eng., etc.)': "Bachelor's degree",
            'Master’s degree (M.A., M.S., M.Eng., MBA, etc.)': "Master's degree",
            'Professional degree (JD, MD, Ph.D, Ed.D, etc.)': "Professional degree",
            'Associate degree (A.A., A.S., etc.)': "Associate degree",
            'Secondary school (e.g. American high school, German Realschule or Gymnasium, etc.)': "Secondary school",
            'Primary/elementary school': "Primary school",
            'Some college/university study without earning a degree': "Some college",
            'Something else': "Other"
        }
        
        analysis_df['EdLevel'] = analysis_df['EdLevel'].map(education_mapping)
        analysis_df = analysis_df.dropna(subset=['EdLevel'])
        
        # Remove extreme outliers (top 1%)
        salary_threshold = analysis_df['ConvertedCompYearly'].quantile(0.99)
        analysis_df = analysis_df[analysis_df['ConvertedCompYearly'] <= salary_threshold]
        
        return analysis_df
        
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()  # Return empty DataFrame on error

# Load data
analysis_df = load_data()

# Check if data loaded successfully
if analysis_df.empty:
    st.error("""
    Could not load the data. Please make sure:
    1. The data file exists at: /content/survey_results_public.csv
    2. The file contains the required columns: EdLevel, Country, ConvertedCompYearly
    """)
    st.stop()

# Sidebar filters
st.sidebar.header("Analysis Configuration")

# Country selection
countries = sorted(analysis_df['Country'].unique())
# Dynamically set default countries from the available data
default_countries = [country for country in ['United States of America', 'United Kingdom', 'Germany', 'India', 'Canada'] if country in countries][:min(3, len(countries))]

selected_countries = st.sidebar.multiselect(
    "Select Countries:",
    options=countries,
    default=default_countries
)

# Education level selection
education_levels = sorted(analysis_df['EdLevel'].unique())
selected_education = st.sidebar.multiselect(
    "Select Education Levels:",
    options=education_levels,
    default=education_levels
)

# Salary range filter
# Check for and handle NaN values in 'ConvertedCompYearly' before calculating min and max
if not analysis_df['ConvertedCompYearly'].dropna().empty:
    min_salary_value = int(analysis_df['ConvertedCompYearly'].min())
    max_salary_value = int(analysis_df['ConvertedCompYearly'].max())
    min_salary, max_salary = st.sidebar.slider(
        "Salary Range (USD):",
        min_value=min_salary_value,
        max_value=max_salary_value,
        value=(int(analysis_df['ConvertedCompYearly'].quantile(0.1)),
               int(analysis_df['ConvertedCompYearly'].quantile(0.9)))
    )
else:
    st.sidebar.warning("No valid salary data to set the salary range slider.")
    min_salary, max_salary = 0, 0 # Set default values if no valid data

# Apply filters
filtered_df = analysis_df[
    (analysis_df['Country'].isin(selected_countries)) &
    (analysis_df['EdLevel'].isin(selected_education)) &
    (analysis_df['ConvertedCompYearly'] >= min_salary) &
    (analysis_df['ConvertedCompYearly'] <= max_salary)
]

# Main content
if filtered_df.empty:
    st.warning("No data available for the selected filters. Please adjust your selection.")
else:
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Respondents", f"{len(filtered_df):,}")

    with col2:
        avg_salary = filtered_df['ConvertedCompYearly'].mean()
        st.metric("Average Salary", f"${avg_salary:,.0f}")

    with col3:
        st.metric("Countries", len(selected_countries))

    with col4:
        st.metric("Education Levels", len(selected_education))

    # Visualization 1: Salary by Education Level
    st.subheader("💰 Salary Distribution by Education Level")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Box plot
    sns.boxplot(data=filtered_df, x='ConvertedCompYearly', y='EdLevel', ax=ax1)
    ax1.set_xlabel("Annual Salary (USD)")
    ax1.set_ylabel("Education Level")
    ax1.set_title("Salary Distribution by Education Level")

    # Bar plot (mean salaries)
    mean_salaries = filtered_df.groupby('EdLevel')['ConvertedCompYearly'].mean().sort_values(ascending=True)
    mean_salaries.plot(kind='barh', ax=ax2, color='skyblue')
    ax2.set_xlabel("Average Annual Salary (USD)")
    ax2.set_title("Average Salary by Education Level")

    plt.tight_layout()
    st.pyplot(fig)

    # Visualization 2: Salary by Country and Education
    st.subheader("🌍 Salary by Country and Education Level")

    if len(selected_countries) > 0 and len(selected_education) > 0:
        # Create a pivot table for heatmap
        pivot_data = filtered_df.pivot_table(
            values='ConvertedCompYearly',
            index='Country',
            columns='EdLevel',
            aggfunc='mean'
        ).fillna(0)

        if not pivot_data.empty and len(pivot_data.columns) > 1 and len(pivot_data) > 1:
            fig, ax = plt.subplots(figsize=(12, 8))
            sns.heatmap(pivot_data, annot=True, fmt=".0f", cmap="YlOrRd", ax=ax)
            ax.set_title("Average Salary by Country and Education Level (USD)")
            st.pyplot(fig)
        else:
            st.info("Not enough data to create a heatmap. Try selecting more countries or education levels.")

    # Visualization 3: Interactive comparison
    st.subheader("📈 Compare Education Levels Across Countries")

    col1, col2 = st.columns([2, 1])

    with col1:
        if len(selected_countries) > 0 and len(selected_education) > 0:
            fig, ax = plt.subplots(figsize=(12, 6))

            # Create a grouped bar plot
            sns.barplot(data=filtered_df, x='Country', y='ConvertedCompYearly',
                       hue='EdLevel', ax=ax, errorbar=None)
            ax.set_xticklabels(ax.get_xticklabels(), rotation=45)
            ax.set_ylabel("Average Salary (USD)")
            ax.set_title("Salary Comparison: Education Levels Across Countries")
            ax.legend(title="Education Level", bbox_to_anchor=(1.05, 1), loc='upper left')
            plt.tight_layout()
            st.pyplot(fig)
        else:
            st.info("Select at least one country and education level to see the comparison.")

    with col2:
        # Summary statistics
        if len(selected_countries) > 0 and len(selected_education) > 0:
            st.write("**Summary Statistics**")
            summary_stats = filtered_df.groupby(['Country', 'EdLevel'])['ConvertedCompYearly'].agg([
                'count', 'mean', 'median'
            ]).round(0)
            st.dataframe(summary_stats.head(10))

    # Raw data preview
    st.subheader("📋 Data Preview")

    with st.expander("View Filtered Data"):
        st.dataframe(filtered_df.head(100))

        # Download button for filtered data
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="Download Filtered Data as CSV",
            data=csv,
            file_name="education_salary_analysis.csv",
            mime="text/csv"
        )

    # Insights section
    st.subheader("💡 Key Insights")

    if len(filtered_df) > 0:
        # Calculate some insights
        highest_paying_edu = filtered_df.groupby('EdLevel')['ConvertedCompYearly'].mean().idxmax()
        highest_paying_country = filtered_df.groupby('Country')['ConvertedCompYearly'].mean().idxmax()
        salary_premium = {}

        for country in selected_countries:
            country_data = filtered_df[filtered_df['Country'] == country]
            if len(country_data['EdLevel'].unique()) > 1:
                bachelor_avg = country_data[country_data['EdLevel'] == "Bachelor's degree"]['ConvertedCompYearly'].mean()
                masters_avg = country_data[country_data['EdLevel'] == "Master's degree"]['ConvertedCompYearly'].mean()
                if not np.isnan(bachelor_avg) and not np.isnan(masters_avg) and bachelor_avg > 0:
                    premium = ((masters_avg - bachelor_avg) / bachelor_avg) * 100
                    salary_premium[country] = premium


        col1, col2 = st.columns(2)

        with col1:
            st.write("**Top Insights:**")
            st.write(f"• Highest paying education level: **{highest_paying_edu}**")
            st.write(f"• Highest paying country: **{highest_paying_country}**")

            if salary_premium:
                max_premium_country = max(salary_premium, key=salary_premium.get)
                st.write(f"• Largest Masters-Bachelor premium: **{max_premium_country}** ({salary_premium[max_premium_country]:.1f}%)")

        with col2:
            st.write("**Recommendations:**")
            st.write("• Consider advanced degrees in high-premium countries")
            st.write("• Compare education ROI across different regions")
            st.write("• Look for countries valuing specific education levels")

# Footer
st.markdown("---")
st.markdown(
    "Data Source: Stack Overflow Developer Survey 2024 | "
    "Note: Salaries are in USD and may be affected by cost of living differences"
)
