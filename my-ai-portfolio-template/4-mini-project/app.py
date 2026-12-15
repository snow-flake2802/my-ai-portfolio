
import streamlit as st
import pandas as pd

# -----------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Social Media Engagement Analyzer",
    page_icon="📊",
    layout="wide"
)

# -----------------------------------
# 2. APPLICATION TITLE
# -----------------------------------

st.title("📊 Social Media Engagement Analyzer")

st.write(
    "Upload your social media dataset to analyse "
    "engagement and identify the best posting time."
)

st.divider()

# -----------------------------------
# 3. CSV FILE UPLOAD
# -----------------------------------

st.header("📁 Upload Social Media Dataset")

uploaded_file = st.file_uploader(
    "Upload your CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:

        # Read CSV file
        df = pd.read_csv(uploaded_file)

        # -----------------------------------
        # 4. VALIDATE REQUIRED COLUMNS
        # -----------------------------------

        required_columns = [
            "post_id",
            "platform",
            "post_type",
            "posted_at",
            "caption",
            "likes",
            "comments",
            "shares"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:

            st.error(
                f"Missing required columns: {missing_columns}"
            )

        elif df.empty:

            st.error("The uploaded CSV file is empty.")

        else:

            st.success("CSV uploaded successfully!")

            # -----------------------------------
            # 5. DATASET PREVIEW
            # -----------------------------------

            st.header("📋 Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            st.write("Total Posts:", len(df))

            # -----------------------------------
            # 6. DATA VALIDATION
            # -----------------------------------

            df["posted_at"] = pd.to_datetime(
                df["posted_at"],
                errors="coerce"
            )

            if df["posted_at"].isna().any():

                st.error(
                    "Some posts have invalid dates. "
                    "Please correct your CSV."
                )

            else:

                # Convert engagement columns to numbers
                numeric_columns = [
                    "likes",
                    "comments",
                    "shares"
                ]

                for col in numeric_columns:
                    df[col] = pd.to_numeric(
                        df[col],
                        errors="coerce"
                    )

                if df[numeric_columns].isna().any().any():

                    st.error(
                        "Likes, comments and shares "
                        "must contain valid numbers."
                    )

                elif (df[numeric_columns] < 0).any().any():

                    st.error(
                        "Engagement values cannot be negative."
                    )

                else:

                    # -----------------------------------
                    # 7. ENGAGEMENT SCORE CALCULATION
                    # -----------------------------------

                    df["engagement_score"] = (
                        df["likes"]
                        + (df["comments"] * 2)
                        + (df["shares"] * 3)
                    )

                    st.divider()

                    st.header("📈 Engagement Analysis")

                    # Calculate average engagement
                    avg_engagement = df[
                        "engagement_score"
                    ].mean()

                    total_posts = len(df)

                    total_likes = df["likes"].sum()

                    total_comments = df["comments"].sum()

                    total_shares = df["shares"].sum()

                    # -----------------------------------
                    # 8. DISPLAY KEY METRICS
                    # -----------------------------------

                    col1, col2, col3, col4 = st.columns(4)

                    col1.metric(
                        "Total Posts",
                        total_posts
                    )

                    col2.metric(
                        "Average Engagement",
                        round(avg_engagement, 2)
                    )

                    col3.metric(
                        "Total Likes",
                        f"{total_likes:,}"
                    )

                    col4.metric(
                        "Total Comments",
                        f"{total_comments:,}"
                    )

                    st.metric(
                        "Total Shares",
                        f"{total_shares:,}"
                    )

                    # -----------------------------------
                    # 9. EXTRACT DAY AND HOUR
                    # -----------------------------------

                    df["day"] = df[
                        "posted_at"
                    ].dt.day_name()

                    df["hour"] = df[
                        "posted_at"
                    ].dt.hour

                    # -----------------------------------
                    # 10. FIND BEST POSTING DAY AND TIME
                    # -----------------------------------

                    best_slots = (
                        df.groupby(
                            ["day", "hour"]
                        )["engagement_score"]
                        .mean()
                        .reset_index()
                    )

                    best_slots = best_slots.sort_values(
                        "engagement_score",
                        ascending=False
                    )

                    best_slot = best_slots.iloc[0]

                    best_day = best_slot["day"]

                    best_hour = int(best_slot["hour"])

                    best_time = (
                        f"{best_day} at {best_hour:02d}:00"
                    )

                    st.divider()

                    st.header("⏰ Best Posting Time")

                    st.success(
                        f"Recommended posting time: {best_time}"
                    )

                    st.write(
                        "Average engagement during this "
                        "day and hour:",
                        round(
                            best_slot["engagement_score"],
                            2
                        )
                    )

                    # -----------------------------------
                    # 11. TOP 10 PERFORMING POSTS
                    # -----------------------------------

                    st.divider()

                    st.header("🏆 Top 10 Performing Posts")

                    top_posts = df.nlargest(
                        10,
                        "engagement_score"
                    )

                    st.dataframe(
                        top_posts[
                            [
                                "post_id",
                                "platform",
                                "post_type",
                                "caption",
                                "likes",
                                "comments",
                                "shares",
                                "engagement_score"
                            ]
                        ],
                        use_container_width=True
                    )

                    # -----------------------------------
                    # 12. DOWNLOAD ANALYSED DATA
                    # -----------------------------------

                    csv_data = df.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        label="Download Analysed Dataset",
                        data=csv_data,
                        file_name="analysed_social_posts.csv",
                        mime="text/csv"
                    )

    except pd.errors.EmptyDataError:

        st.error("The uploaded CSV file is empty.")

    except Exception as e:

        st.error(
            f"An error occurred while processing the file: {e}"
        )

else:

    st.info(
        "Please upload your social_posts.csv file to begin."
    )

# -----------------------------------
# 13. FOOTER
# -----------------------------------

st.divider()

st.caption(
    "Generative AI | Social Media Engagement Analyzer"
)

