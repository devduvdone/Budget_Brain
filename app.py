
import streamlit as st
import pandas as pd
import google.generativeai as genai
import os
# Page config
st.set_page_config(page_title="BudgetBrain", page_icon="💰", layout="wide")

# Title
st.title("💰 BudgetBrain - AI Financial Advisor")
st.write("Upload your spending data and get personalized financial insights!")

# Sidebar for API key
with st.sidebar:
    st.header("⚙️ Settings") 
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
    else:
        api_key = st.sidebar.text_input("Enter your Gemini API Key:", type="password")
    st.markdown("[Get your API key here](https://aistudio.google.com/app/apikey)")
    
    st.markdown("---")
    st.subheader("📋 Template Format")
    st.markdown("""
    Your Excel/CSV can have any format! Examples:
    - **Simple:** Category, Amount, Type
    - **Detailed:** Date, Description, Amount, Type
    - **Bank Style:** Date, Debit, Credit
    
    AI will figure it out! 🧠
    """)
    
    # Download template button
    st.markdown("---")
    st.download_button(
        label="📥 Download Sample Template",
        data="""Category,Amount,Type,Notes
Salary,50000,Income,Monthly salary
Freelance,5000,Income,Side project
Food,4500,Expense,Groceries and dining
Rent,12000,Expense,Monthly rent
Transport,1500,Expense,Fuel and metro
Entertainment,2000,Expense,Movies and subscriptions
Utilities,1000,Expense,Electric and water
Shopping,3000,Expense,Clothes and gadgets
Healthcare,500,Expense,Medical checkup
Emergency Fund,5000,Savings,Monthly savings
Mutual Funds,3000,Investment,SIP""",
        file_name="budget_template.csv",
        mime="text/csv"
    )

# Main content
if not api_key:
    st.warning("👈 Please enter your Gemini API key in the sidebar to get started!")
    st.info("""
    **How it works:**
    1. Download the sample template (or use your own format!)
    2. Fill in your financial data
    3. Upload the file
    4. Get AI-powered financial insights!
    """)
else:
    # Configure Gemini
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash-lite')
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Upload your spending data (Excel or CSV)",
        type=["csv", "xlsx", "xls"]
    )
    
    if uploaded_file is not None:
        try:
            # Read the file
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            
            # Display raw data
            with st.expander("📊 View Your Data"):
                st.dataframe(df, use_container_width=True)
            
            # Analyze button
            if st.button("🧠 Analyze My Finances", type="primary"):
                with st.spinner("Analyzing your financial data..."):
                    
                    # Convert entire dataframe to string for AI
                    data_as_text = df.to_string()
                    column_list = list(df.columns)
                    row_count = len(df)
                    
                    # Show what we're sending to AI
                    st.markdown("---")
                    st.subheader("🧠 AI Financial Analysis")
                    
                    # Create prompt for AI
                    prompt = f"""You are an expert financial advisor with data analysis skills. A user has uploaded financial data for analysis.

UPLOADED DATA:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Columns: {', '.join(column_list)}
Total Rows: {row_count}

Data Preview:
{data_as_text}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

YOUR ANALYSIS TASK:

**STEP 1: VALIDATE THE DATA**
First, determine if this is valid financial data:
- Does it contain income, spending, savings, or transaction information?
- Can you extract meaningful financial insights from it?
- If this is NOT financial data (e.g., random numbers, unrelated data), respond with:
  "❌ **This doesn't appear to be financial data.** Please upload a file containing income, expenses, categories, transactions, or savings information."

**STEP 2: INTERPRET THE STRUCTURE** (Only if it IS financial data)
Since users can upload data in any format, you need to:
- Figure out which columns represent what (income, expenses, categories, amounts, dates, etc.)
- Don't assume column names - interpret based on content
- Work with whatever structure they provided
- Extract key financial metrics

**STEP 3: PROVIDE COMPREHENSIVE ANALYSIS** (Only if data is valid)

Format your response EXACTLY like this:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 **DATA INTERPRETATION**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
(Explain how you interpreted the data structure - which columns mean what)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 **FINANCIAL SUMMARY**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- Total Income: ₹X
- Total Expenses: ₹X
- Total Savings/Investment: ₹X
- Savings Rate: X%
- Net Position: ₹X (income - expenses - savings)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 **SPENDING BREAKDOWN**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
(List categories with amounts and percentages of income)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ **GOOD FINANCIAL HABITS**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. [Specific positive behavior with numbers]
2. [Another good habit]
3. [Another good habit]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ **AREAS TO IMPROVE**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. [Specific concern with percentages/amounts]
2. [Another area of concern]
3. [Another area of concern]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 **ACTIONABLE SUGGESTIONS**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. **[Action]** - [Specific recommendation with amount]
   Potential Savings: ₹X/month
   
2. **[Action]** - [Specific recommendation]
   Potential Savings: ₹X/month
   
3. **[Action]** - [Specific recommendation]
   Potential Savings: ₹X/month

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 **30-DAY ACTION PLAN**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
**This Month:**
1. [Specific action with deadline]
2. [Specific action with deadline]
3. [Specific action with deadline]

**Next 3 Months:**
- [Longer-term goal]
- [Longer-term goal]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 **BENCHMARK COMPARISON**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Compare against ideal budgeting rules:
- **50/30/20 Rule:** 50% needs, 30% wants, 20% savings
- **Housing:** Should be <30% of income
- **Savings Rate:** Should be 20%+ of income

Show how they compare to these benchmarks.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏆 **FINANCIAL HEALTH SCORE: X/10**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
(Brief justification of the score)

IMPORTANT NOTES:
- Use ₹ for Indian Rupee context
- Be encouraging but honest
- Give specific numbers, not vague advice
- If the data is incomplete, work with what you have and mention what's missing
- Be flexible with data formats - make intelligent assumptions
"""

                    # Get AI response
                    with st.spinner("AI is analyzing your finances..."):
                        try:
                            response = model.generate_content(prompt)
                            st.markdown(response.text)
                            st.success("✅ Analysis Complete!")
                        except Exception as ai_error:
                            st.error(f"❌ AI Analysis Error: {str(ai_error)}")
                            st.info("Try rephrasing your data or check your API key.")
                        
        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")
            st.info("Make sure your file is a valid CSV or Excel file.")
            
            # Detailed error info
            with st.expander("🔍 Technical Details"):
                st.code(str(e))
                st.write("**Troubleshooting:**")
                st.write("1. Make sure the file is not corrupted")
                st.write("2. Check if the file has at least one row of data")
                st.write("3. Try re-downloading the template and filling it again")
                st.write("4. If using Excel, try saving as CSV format instead")