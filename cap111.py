import streamlit as st
import pandas as pd
import plotly.express as px
import random

try:
    import google.generativeai as genai
except Exception:
    genai = None

st.set_page_config(page_title="FinBuddy AI", layout="wide")

st.title("💰 FinBuddy – AI Financial Advisor System")
st.markdown("### Smart Finance Dashboard + AI Assistant")

@st.cache_data
def load_data():
    random.seed(42)

    merchants = [
        "Amazon", "Flipkart", "Swiggy", "Zomato", "Reliance Mart", "DMart",
        "Myntra", "Ajio", "Uber", "Ola", "BookMyShow", "Netflix", "Spotify",
        "Apple Store", "Nike", "Adidas", "PVR", "Starbucks", "McDonalds",
        "KFC", "Croma", "Reliance Digital", "Tata Cliq", "Nykaa", "BigBasket",
        "JioMart", "IRCTC", "MakeMyTrip", "Apollo Pharmacy", "MedPlus",
        "HDFC Bank", "SBI", "Google Pay", "PhonePe", "Electricity Board",
        "Airtel", "Jio Fiber", "Udemy", "Coursera", "Mutual Fund SIP"
    ]

    categories = [
        "Shopping", "Food", "Travel", "Entertainment", "Bills",
        "Healthcare", "Education", "Investment", "Banking", "Grocery"
    ]

    data = []

    for i in range(800):
        merchant = random.choice(merchants)
        category = random.choice(categories)
        amount = random.randint(100, 60000)

        if amount > 45000:
            is_fraud = random.choice([0, 1, 1])
        elif amount > 25000:
            is_fraud = random.choice([0, 0, 1])
        else:
            is_fraud = random.choice([0, 0, 0, 0, 1])

        data.append({
            "transaction_id": i + 1,
            "merchant": merchant,
            "category": category,
            "amount": amount,
            "is_fraud": is_fraud
        })

    return pd.DataFrame(data)


df = load_data()
st.success("✅ Dataset Loaded Successfully")

# ======================================================
# SIDEBAR
# ======================================================

st.sidebar.title("📌 Navigation")

menu = st.sidebar.radio(
    "Choose Feature",
    [
        "Dashboard",
        "Expense Analyzer",
        "AI Chatbot",
        "EMI Calculator",
        "SIP Calculator",
        "Goal Planner",
        "Fraud Detection",
        "Budget Planner",
        "Financial Health Score"
    ]
)

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ AI Settings")

api_key = st.sidebar.text_input(
    "Enter Gemini API Key",
    type="password"
)

# ======================================================
# DASHBOARD
# ======================================================

if menu == "Dashboard":
    st.subheader("📊 Financial Dashboard")
    st.dataframe(df.head(25))

    total_spending = df["amount"].sum()
    avg_spending = df["amount"].mean()
    max_spending = df["amount"].max()
    fraud_count = int(df["is_fraud"].sum())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💸 Total Spending", f"₹{total_spending:,.2f}")
    col2.metric("📊 Average Spending", f"₹{avg_spending:,.2f}")
    col3.metric("🔥 Highest Transaction", f"₹{max_spending:,.2f}")
    col4.metric("🚨 Fraud Cases", fraud_count)

    fig1 = px.histogram(df, x="amount", title="Transaction Amount Distribution", nbins=30)
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("📂 Category Wise Spending")
    cat = df.groupby("category")["amount"].sum().reset_index().sort_values(by="amount", ascending=False)
    fig2 = px.pie(cat, values="amount", names="category", title="Category Wise Spending")
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("🏪 Top Merchants")
    top = df["merchant"].value_counts().head(10).reset_index()
    top.columns = ["merchant", "count"]
    fig3 = px.bar(top, x="merchant", y="count", title="Top 10 Merchants")
    st.plotly_chart(fig3, use_container_width=True)

# ======================================================
# EXPENSE ANALYZER
# ======================================================

elif menu == "Expense Analyzer":
    st.subheader("💸 Smart Expense Analyzer")

    category = st.selectbox(
        "Select Expense Category",
        [
            "Shopping", "Food", "Travel", "Entertainment", "Bills",
            "Healthcare", "Education", "Investment", "Banking", "Grocery"
        ]
    )

    monthly_budget = st.number_input("Enter Monthly Budget for this Category (₹)", min_value=100, value=10000)
    expense_amount = st.number_input("Enter Customer Expense Amount (₹)", min_value=0, value=1000)
    description = st.text_input("Expense Description", placeholder="Example: hospital bill, electricity bill, food order")

    if st.button("🔍 Analyze Expense"):
        remaining = monthly_budget - expense_amount
        used_percent = (expense_amount / monthly_budget) * 100 if monthly_budget > 0 else 0
        score = max(0, 100 - used_percent)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Category", category)
        col2.metric("Expense", f"₹{expense_amount:,.2f}")
        col3.metric("Remaining Budget", f"₹{remaining:,.2f}")
        col4.metric("Budget Used", f"{used_percent:.2f}%")

        if used_percent <= 50:
            st.success("✅ Excellent! Spending is under control.")
            advice = "Your spending is under control. Continue following your budget consistently."
        elif used_percent <= 80:
            st.warning("⚠ Moderate Spending. You should be a little careful.")
            advice = "Your expense is getting close to your budget limit. Plan your next purchases carefully."
        else:
            st.error("🚨 High Spending Alert!")
            advice = "Your expense has reached or almost exceeded your budget. Reduce spending in this category."

        st.subheader("📌 Smart Recommendation")
        st.write(advice)

        st.subheader("📊 Budget Utilization Chart")
        fig = px.pie(values=[expense_amount, max(0, remaining)], names=["Spent", "Remaining"], title=f"{category} Budget Usage")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("🧾 Customer Expense Summary")
        st.write(f"Category: {category}")
        st.write(f"Description: {description if description else 'Not provided'}")
        st.write(f"Expense Amount: ₹{expense_amount:,.2f}")
        st.write(f"Monthly Budget: ₹{monthly_budget:,.2f}")
        st.write(f"Financial Score for this expense: {score:.0f}/100")
# ======================================================
# AI CHATBOT
# ======================================================

elif menu == "AI Chatbot":

    st.subheader("🤖 AI Financial Advisor Chatbot")

    st.info(
        "Enter Gemini API key in Sidebar Settings. If API fails, FinBuddy will provide offline smart advice."
    )

    user_input = st.text_area(
        "Ask Your Financial Question",
        placeholder="Example: My salary is ₹50000 and I want a loan of ₹200000"
    )

    def offline_finance_advice(user_question):

        question = user_question.lower()

        # ---------------- BANK / LOAN COMPARISON ----------------
        if "which bank" in question or "best bank" in question or "bank will be best" in question or "bank is best" in question or "compare bank" in question:

            return """
### 🏦 Best Bank for Taking a Loan

The best bank depends on the loan type, interest rate, processing fee, repayment flexibility, and your credit profile.

### ✅ Good Bank Options

• **SBI** – Good for home loans, education loans, and lower interest public-sector options.
• **HDFC Bank** – Good for quick personal loans and fast approval.
• **ICICI Bank** – Good for digital loan process and flexible EMI options.
• **Axis Bank** – Good for salaried customers and personal loans.
• **Bank of Baroda / PNB** – Good public-sector options for stable interest rates.

### 📌 What You Should Compare

• Interest rate
• Processing fee
• EMI amount
• Loan tenure
• Prepayment charges
• Required documents
• Approval time

### ✅ Recommendation

For lower interest, compare **SBI, Bank of Baroda, and PNB**.  
For faster approval, compare **HDFC Bank, ICICI Bank, and Axis Bank**.
"""

        # ---------------- HOME LOAN ----------------
        elif "home loan" in question or "house loan" in question:

            return """
### 🏠 Home Loan Advice

For a home loan, you should focus on low interest rate, long repayment tenure, and low processing charges.

### ✅ Best Options to Compare

• SBI
• Bank of Baroda
• HDFC Bank
• ICICI Bank
• PNB Housing Finance

### 📌 Important Points

• Keep EMI below 30–40% of monthly income.
• Choose a longer tenure if you want lower EMI.
• Check prepayment and foreclosure charges.
• Maintain a good credit score before applying.
• Keep at least 6 months of expenses as emergency fund.

### ✅ Recommendation

For a home loan, start by comparing **SBI, Bank of Baroda, and HDFC Bank** because they are commonly preferred for competitive home loan offers.
"""

        # ---------------- PERSONAL LOAN ----------------
        elif "personal loan" in question:

            return """
### 💳 Personal Loan Advice

Personal loans are useful for urgent needs, but they usually have higher interest rates than home or education loans.

### ✅ Banks to Compare

• HDFC Bank
• ICICI Bank
• Axis Bank
• Kotak Mahindra Bank
• SBI

### 📌 Before Taking a Personal Loan

• Check the interest rate carefully.
• Avoid borrowing more than required.
• Compare processing fees.
• Check EMI affordability.
• Avoid personal loans for unnecessary shopping or luxury expenses.

### ✅ Recommendation

Take a personal loan only if it is necessary. Compare **HDFC, ICICI, Axis Bank, and SBI** before applying.
"""

        # ---------------- EDUCATION LOAN ----------------
        elif "education loan" in question or "student loan" in question:

            return """
### 🎓 Education Loan Advice

Education loans can be helpful for higher studies, but you should compare interest rate, moratorium period, and repayment rules.

### ✅ Banks to Compare

• SBI Education Loan
• Bank of Baroda Education Loan
• Canara Bank Education Loan
• HDFC Credila
• Axis Bank Education Loan

### 📌 Important Points

• Check if collateral is required.
• Understand the repayment start date.
• Compare interest rates and processing fees.
• Check moratorium period benefits.
• Borrow only the amount needed for education expenses.

### ✅ Recommendation

For education loans, compare **SBI, Bank of Baroda, and Canara Bank** first.
"""

        # ---------------- CAR LOAN ----------------
        elif "car loan" in question or "vehicle loan" in question:

            return """
### 🚗 Car Loan Advice

A car loan should be affordable and should not disturb your monthly budget.

### ✅ Banks to Compare

• SBI
• HDFC Bank
• ICICI Bank
• Axis Bank
• Bank of Baroda

### 📌 Important Points

• Pay a higher down payment if possible.
• Keep EMI within your budget.
• Compare interest rates and processing fees.
• Check prepayment charges.
• Avoid a very long tenure because it increases total interest.

### ✅ Recommendation

Compare **SBI, HDFC Bank, and ICICI Bank** before taking a car loan.
"""

        # ---------------- EMI AFFORDABILITY ----------------
        elif "emi" in question and ("salary" in question or "income" in question or "afford" in question or "can i" in question):

            return """
### 🧮 EMI Affordability Advice

Your EMI should generally stay below 30–40% of your monthly income.

### 📌 Simple Rule

• If income is ₹50,000, safe EMI is around ₹15,000–₹20,000.
• If income is ₹80,000, safe EMI is around ₹24,000–₹32,000.
• If income is ₹1,00,000, safe EMI is around ₹30,000–₹40,000.

### ✅ Before Finalizing EMI

• Check your monthly expenses.
• Keep emergency savings.
• Avoid multiple loans at the same time.
• Choose a tenure that keeps EMI comfortable.

### ✅ Recommendation

Select an EMI that you can pay comfortably even after rent, food, bills, and savings.
"""

        # ---------------- LOAN ELIGIBILITY ----------------
        elif "eligibility" in question or "eligible" in question or "credit score" in question:

            return """
### 📋 Loan Eligibility Advice

Loan eligibility depends on income, credit score, job stability, existing EMI, and repayment history.

### ✅ How to Improve Loan Eligibility

• Maintain a credit score above 750.
• Pay existing EMIs and credit card bills on time.
• Reduce existing debt.
• Show stable monthly income.
• Avoid applying to too many banks at the same time.

### 📌 Banks Usually Check

• Monthly income
• CIBIL score
• Current loans
• Employment stability
• Bank statement

### ✅ Recommendation

Improve your credit score and reduce existing debt before applying for a loan.
"""

        # ---------------- LOAN PREPAYMENT ----------------
        elif "prepay" in question or "prepayment" in question or "repay loan" in question or "close loan" in question:

            return """
### 💸 Loan Prepayment Advice

Prepaying a loan can reduce your total interest burden, but you should check charges before doing it.

### ✅ Prepay Loan If

• Interest rate is high.
• You have extra savings.
• You already have an emergency fund.
• There are no high prepayment charges.

### ❌ Avoid Prepayment If

• You do not have emergency savings.
• Prepayment penalty is high.
• You need money for important goals.

### ✅ Recommendation

Prepay high-interest loans first, but keep emergency savings before making any large payment.
"""

        # ---------------- GENERAL LOAN ----------------
        elif "loan" in question or "emi" in question:

            return """
### 🏦 Loan Advice

A loan can be useful if it supports an important need, but it should be planned carefully.

### 📌 Before Taking a Loan

• Compare interest rates from at least 3 banks.
• Keep EMI below 30–40% of income.
• Check processing fees and hidden charges.
• Choose a suitable tenure.
• Avoid high-interest loans.
• Maintain an emergency fund.

### ✅ Recommendation

Take a loan only if the EMI is affordable and the purpose is important.
"""

        # ---------------- SIP TARGET AMOUNT ----------------
        elif "sip" in question and ("10 lakh" in question or "target" in question or "goal" in question or "reach" in question):

            return """
### 📈 SIP Goal Planning Advice

SIP is a good method for achieving long-term financial goals.

### 📌 Example

If your target is ₹10 lakh in 5 years, you need to invest regularly and choose a suitable expected return.

### ✅ What to Do

• Decide your target amount.
• Decide time period.
• Choose mutual fund category based on risk.
• Start monthly SIP.
• Review your investment every 6 months.

### ✅ Recommendation

For long-term goals, start SIP early and increase it gradually every year.
"""

        # ---------------- SIP VS FD ----------------
        elif ("sip" in question and "fd" in question) or "fixed deposit" in question:

            return """
### 📊 SIP vs Fixed Deposit

Both SIP and FD are useful, but they serve different purposes.

### ✅ SIP

• Better for long-term wealth creation.
• Returns are market-linked.
• Risk is higher than FD.
• Good for goals above 5 years.

### ✅ Fixed Deposit

• Safer than SIP.
• Fixed return.
• Lower risk.
• Good for short-term savings.

### ✅ Recommendation

Use FD for safety and short-term goals. Use SIP for long-term wealth creation.
"""

        # ---------------- BEGINNER INVESTMENT ----------------
        elif "beginner" in question or "where should i invest" in question or "start investing" in question:

            return """
### 🌱 Beginner Investment Advice

If you are a beginner, start with simple and low-risk investment options.

### ✅ Good Starting Options

• Emergency fund in savings account or FD
• SIP in diversified mutual funds
• PPF for long-term safe investment
• Recurring deposit for disciplined saving

### 📌 Important Tips

• Do not invest without understanding risk.
• Start with small amounts.
• Avoid risky tips from social media.
• Invest regularly instead of waiting for the perfect time.

### ✅ Recommendation

First build an emergency fund, then start a small SIP for long-term goals.
"""

        # ---------------- GENERAL INVESTMENT ----------------
        elif "sip" in question or "investment" in question or "mutual fund" in question or "invest" in question:

            return """
### 📈 Investment Advice

Investment helps you grow money over time, but you should choose options based on your risk level and goal.

### ✅ Investment Options

• SIP for long-term wealth creation
• FD for safety
• PPF for long-term tax-saving
• Gold for diversification
• Index funds for simple market exposure

### 📌 Important Points

• Diversify your investments.
• Do not invest all money in one place.
• Keep emergency fund before investing.
• Stay invested for long-term goals.

### ✅ Recommendation

For beginners, start with emergency fund + SIP + safe investment options.
"""

        # ---------------- SAVING WITH SALARY ----------------
        elif "salary" in question and ("budget" in question or "manage" in question or "save" in question):

            return """
### 💰 Salary Budget Plan

You can use the 50-30-20 rule to manage your monthly salary.

### ✅ Budget Rule

• 50% for needs like rent, food, bills, transport
• 30% for wants like shopping, entertainment, eating out
• 20% for savings and investments

### 📌 Example

If your salary is ₹50,000:
• Needs: ₹25,000
• Wants: ₹15,000
• Savings: ₹10,000

### ✅ Recommendation

Track expenses every month and save at least 20% of your salary.
"""

        # ---------------- EMERGENCY FUND ----------------
        elif "emergency fund" in question:

            return """
### 🛡️ Emergency Fund Advice

An emergency fund protects you during job loss, medical needs, or urgent expenses.

### ✅ How Much to Save

• Students: 2–3 months of expenses
• Salaried person: 6 months of expenses
• Family responsibility: 6–12 months of expenses

### 📌 Where to Keep It

• Savings account
• Fixed deposit
• Liquid fund

### ✅ Recommendation

Build an emergency fund before taking big loans or risky investments.
"""

        # ---------------- GENERAL SAVING ----------------
        elif "save" in question or "saving" in question or "budget" in question or "expense" in question:

            return """
### 💰 Saving / Budget Advice

Saving becomes easier when you track spending and follow a monthly plan.

### ✅ Practical Tips

• Follow the 50-30-20 rule.
• Save at least 20% of your income.
• Track expenses every week.
• Reduce unnecessary subscriptions.
• Avoid impulse shopping.
• Use auto-saving every month.

### ✅ Recommendation

Create a fixed monthly saving target and transfer that amount immediately after receiving income.
"""

        # ---------------- FRAUD OTP ----------------
        elif "otp" in question or "pin" in question or "cvv" in question:

            return """
### 🚨 OTP / PIN / CVV Safety Advice

You should never share OTP, PIN, CVV, or passwords with anyone.

### ❌ Not Safe

• Sharing OTP with bank staff
• Sharing card CVV on phone
• Entering PIN on unknown websites
• Sharing passwords through messages

### ✅ What to Do

• Contact bank only through official number.
• Block card if details are shared.
• Enable SMS and email alerts.
• Report suspicious activity immediately.

### ✅ Recommendation

Never share OTP, PIN, or CVV. Banks never ask for these details.
"""

        # ---------------- SUSPICIOUS LINK ----------------
        elif "link" in question or "suspicious" in question or "scam" in question or "fraud" in question or "cyber" in question:

            return """
### 🚨 Online Fraud Safety Advice

Suspicious links can be used to steal banking details or personal information.

### ✅ What You Should Do

• Do not click unknown payment links.
• Do not enter OTP, PIN, CVV, or password.
• Verify sender details.
• Report suspicious messages to your bank.
• Change passwords if you clicked the link.
• Block card if banking details were entered.

### ✅ Recommendation

Use only official banking apps and websites for financial transactions.
"""

        # ---------------- TAX ----------------
        elif "tax" in question or "80c" in question or "ppf" in question or "elss" in question:

            return """
### 🧾 Tax Saving Advice

Tax planning helps you reduce tax legally and organize your investments.

### ✅ Common Tax-Saving Options

• PPF
• ELSS mutual funds
• LIC premium
• EPF
• National Savings Certificate
• Home loan principal repayment

### 📌 Important Points

• Compare old and new tax regime.
• Keep investment proofs.
• Start tax planning early.
• Do not invest only for tax saving; check returns and lock-in period.

### ✅ Recommendation

For Section 80C, compare PPF, ELSS, EPF, and LIC based on your goal and risk level.
"""

        # ---------------- GOAL PLANNING ----------------
        elif "goal" in question or "laptop" in question or "car" in question or "education" in question or "trip" in question:

            return """
### 🎯 Financial Goal Planning Advice

Goal planning helps you save money with a clear target and timeline.

### ✅ Steps

• Decide your goal amount.
• Decide time period.
• Divide the amount monthly.
• Keep money in a safe option if the goal is short-term.
• Use SIP if the goal is long-term.

### 📌 Example

If your goal is ₹1,20,000 in 12 months, save ₹10,000 per month.

### ✅ Recommendation

For short-term goals, use savings account or FD. For long-term goals, use SIP.
"""

        # ---------------- DEFAULT PERSONALIZED ----------------
        else:

            return f"""
### ✅ Personalized Financial Advice

You asked: **{user_question}**

### 📌 Practical Answer

• Identify your financial goal clearly.
• Compare available options before making a decision.
• Check cost, risk, return, and affordability.
• Avoid high-interest debt.
• Maintain emergency savings.
• Track your monthly income and expenses.

### ✅ Recommendation

Choose the option that is affordable, low-risk, and suitable for your financial goal.
"""

    if st.button("🚀 Get Financial Advice"):

        if user_input.strip() == "":
            st.warning("⚠ Please enter your question")

        else:

            ai_answer_generated = False

            if api_key.strip() != "" and genai is not None:

                try:

                    genai.configure(api_key=api_key)

                    model = genai.GenerativeModel("gemini-2.0-flash")

                    prompt = f"""
                    You are FinBuddy AI.

                    Act as:
                    - Financial Advisor
                    - Budget Planner
                    - Investment Guide
                    - Loan Consultant
                    - Fraud Detection Expert

                    User Question:
                    {user_input}

                    Rules:
                    - Answer according to the user's exact question
                    - Do not give the same generic answer for different questions
                    - Use simple English only
                    - Do not use Hindi or Hinglish
                    - Give specific and practical suggestions
                    - If user asks about banks, compare bank options
                    - If user asks about EMI, explain affordability
                    - If user asks about investment, explain suitable options
                    - Give examples and calculations if needed
                    - Use bullet points
                    - End with a clear recommendation
                    """

                    response = model.generate_content(prompt)

                    st.success("✅ AI Financial Advice Generated")
                    st.write(response.text)

                    ai_answer_generated = True

                except Exception as e:

                    st.warning(
                        "⚠ Gemini API issue detected. Offline smart advice shown instead."
                    )

                    with st.expander("Show API Error"):
                        st.write(e)

            if not ai_answer_generated:

                st.success("✅ Smart Financial Advice Generated")
                st.write(
                    offline_finance_advice(user_input)
                    
                )
                
# ======================================================
# EMI CALCULATOR
# ======================================================
elif menu == "EMI Calculator":
    st.subheader("🏦 EMI Calculator")

    loan = st.number_input("Loan Amount (₹)", min_value=1000, value=500000)
    rate = st.number_input("Annual Interest Rate (%)", min_value=0.1, value=8.5)
    years = st.number_input("Loan Tenure (Years)", min_value=1, value=5)

    r = rate / (12 * 100)
    n = years * 12
    emi = (loan * r * ((1 + r) ** n)) / (((1 + r) ** n) - 1)
    total_payment = emi * n
    interest = total_payment - loan

    col1, col2, col3 = st.columns(3)
    col1.metric("Monthly EMI", f"₹{emi:,.2f}")
    col2.metric("Total Payment", f"₹{total_payment:,.2f}")
    col3.metric("Total Interest", f"₹{interest:,.2f}")

    fig = px.pie(values=[loan, interest], names=["Principal", "Interest"], title="Loan Payment Breakdown")
    st.plotly_chart(fig, use_container_width=True)

# ======================================================
# SIP CALCULATOR
# ======================================================

elif menu == "SIP Calculator":
    st.subheader("📈 SIP Calculator")

    sip = st.number_input("Monthly Investment (₹)", min_value=100, value=5000)
    years = st.number_input("Investment Years", min_value=1, value=10)
    return_rate = st.slider("Expected Annual Return (%)", 1, 25, 12)

    months = years * 12
    r = return_rate / 12 / 100
    future_value = sip * (((1 + r) ** months - 1) / r) * (1 + r)
    invested = sip * months
    profit = future_value - invested

    col1, col2, col3 = st.columns(3)
    col1.metric("Invested Amount", f"₹{invested:,.2f}")
    col2.metric("Estimated Profit", f"₹{profit:,.2f}")
    col3.metric("Future Value", f"₹{future_value:,.2f}")

    fig = px.pie(values=[invested, profit], names=["Invested Amount", "Estimated Profit"], title="SIP Growth Breakdown")
    st.plotly_chart(fig, use_container_width=True)

# ======================================================
# GOAL PLANNER
# ======================================================

elif menu == "Goal Planner":
    st.subheader("🎯 Goal Planner")

    goal_name = st.text_input("Goal Name", value="Laptop / Education / Trip")
    goal = st.number_input("Goal Amount (₹)", min_value=1000, value=500000)
    years = st.number_input("Years to Achieve Goal", min_value=1, value=5)

    monthly = goal / (years * 12)
    yearly = goal / years

    col1, col2 = st.columns(2)
    col1.metric("Monthly Saving Required", f"₹{monthly:,.2f}")
    col2.metric("Yearly Saving Required", f"₹{yearly:,.2f}")

    st.success(f"To achieve your goal '{goal_name}', save ₹{monthly:,.2f} every month.")

# ======================================================
# FRAUD DETECTION
# ======================================================

elif menu == "Fraud Detection":
    st.subheader("🚨 Smart Fraud Detection System")

    amount = st.number_input("Transaction Amount (₹)", min_value=0, value=1000)
    merchant = st.text_input("Merchant Name", placeholder="Example: Amazon, Unknown Merchant")
    location = st.text_input("Transaction Location", placeholder="Example: India, Unknown, Foreign")

    transaction_type = st.selectbox(
        "Transaction Type",
        ["UPI Payment", "Credit Card", "Debit Card", "Bank Transfer", "Online Purchase", "ATM Withdrawal"]
    )

    is_unknown_merchant = st.checkbox("Is merchant unknown?")
    is_foreign_location = st.checkbox("Is location unusual/foreign?")
    otp_shared = st.checkbox("Was OTP/PIN shared?")

    if st.button("🔍 Detect Fraud Risk"):
        risk_score = 0
        reasons = []

        if amount > 50000:
            risk_score += 40
            reasons.append("High transaction amount")
        elif amount > 20000:
            risk_score += 25
            reasons.append("Moderate-high transaction amount")

        if transaction_type in ["Bank Transfer", "ATM Withdrawal"]:
            risk_score += 15
            reasons.append("Risk-sensitive transaction type")

        if is_unknown_merchant:
            risk_score += 20
            reasons.append("Unknown merchant")

        if is_foreign_location:
            risk_score += 20
            reasons.append("Unusual/foreign location")

        if otp_shared:
            risk_score += 50
            reasons.append("OTP/PIN shared")

        risk_score = min(risk_score, 100)

        col1, col2 = st.columns(2)
        col1.metric("Fraud Risk Score", f"{risk_score}%")
        col2.metric("Transaction Amount", f"₹{amount:,.2f}")

        if risk_score >= 70:
            st.error("🚨 High Fraud Risk Detected")
            recommendation = "Hold the transaction and verify it with your bank or customer support."
        elif risk_score >= 35:
            st.warning("⚠ Medium Fraud Risk")
            recommendation = "Carefully verify the transaction details."
        else:
            st.success("✅ Transaction Looks Safe")
            recommendation = "The transaction appears low risk, but keep alerts enabled."

        st.subheader("📌 Risk Reasons")
        if reasons:
            for reason in reasons:
                st.write(f"• {reason}")
        else:
            st.write("• No major risk factor detected")

        st.subheader("✅ Recommendation")
        st.write(recommendation)

    st.markdown("---")
    st.subheader("📊 Dataset Fraud Overview")

    fraud_count = int(df["is_fraud"].sum())
    total_transactions = len(df)
    fraud_percent = (fraud_count / total_transactions) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Transactions", total_transactions)
    col2.metric("Detected Fraud Cases", fraud_count)
    col3.metric("Fraud Percentage", f"{fraud_percent:.2f}%")

    fig5 = px.pie(df, names="is_fraud", title="Fraud vs Non-Fraud Transactions")
    st.plotly_chart(fig5, use_container_width=True)

# ======================================================
# BUDGET PLANNER
# ======================================================

elif menu == "Budget Planner":
    st.subheader("📒 Monthly Budget Planner")

    income = st.number_input("Monthly Income (₹)", min_value=1000, value=50000)

    needs = income * 0.50
    wants = income * 0.30
    savings = income * 0.20

    col1, col2, col3 = st.columns(3)
    col1.metric("Needs 50%", f"₹{needs:,.2f}")
    col2.metric("Wants 30%", f"₹{wants:,.2f}")
    col3.metric("Savings 20%", f"₹{savings:,.2f}")

    fig = px.pie(values=[needs, wants, savings], names=["Needs", "Wants", "Savings"], title="50-30-20 Budget Rule")
    st.plotly_chart(fig, use_container_width=True)

# ======================================================
# FINANCIAL HEALTH SCORE
# ======================================================

elif menu == "Financial Health Score":
    st.subheader("📈 Financial Health Score")

    income = st.number_input("Monthly Income (₹)", min_value=1000, value=50000)
    expenses = st.number_input("Monthly Expenses (₹)", min_value=0, value=30000)
    savings = st.number_input("Monthly Savings (₹)", min_value=0, value=10000)
    emi = st.number_input("Monthly EMI (₹)", min_value=0, value=5000)

    score = 100

    if income > 0:
        expense_ratio = expenses / income
        saving_ratio = savings / income
        emi_ratio = emi / income

        if expense_ratio > 0.70:
            score -= 25
        elif expense_ratio > 0.50:
            score -= 10

        if saving_ratio < 0.10:
            score -= 25
        elif saving_ratio < 0.20:
            score -= 10

        if emi_ratio > 0.40:
            score -= 25
        elif emi_ratio > 0.30:
            score -= 10

    score = max(0, min(100, score))

    st.metric("Your Financial Health Score", f"{score}/100")

    if score >= 80:
        st.success("✅ Excellent financial health")
    elif score >= 60:
        st.warning("⚠ Good, but improvement possible")
    else:
        st.error("🚨 Needs financial improvement")

    st.subheader("📌 Suggestions")
    st.write("""
    • Keep expenses around 50% of your income.  
    • Target at least 20% savings.  
    • EMI should not exceed 30–40% of your income.  
    • Maintain an emergency fund.  
    """)

# ======================================================
# FOOTER
# ======================================================

st.markdown("---")
st.markdown(
    """
    ### 👨‍💻 Developed By:
    1. Dhruvisha Padhiyar  
    2. Sonakshi Pasvan  
    3. Kinjal Prajapati
    """
)
st.markdown("### 🎓 Capstone Project – Finance + Generative AI")
