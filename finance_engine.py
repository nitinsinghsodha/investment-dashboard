import yfinance as yf
import pandas as pd
import numpy as np

def get_company_data(ticker_symbol):
    """
    Fetches financial data for a given ticker symbol using yfinance.
    Returns a dataframe formatted for the dashboard and a possible error message.
    """
    try:
        ticker = yf.Ticker(ticker_symbol)
        
        # Access financial statements
        financials = ticker.financials
        balance_sheet = ticker.balance_sheet
        cashflow = ticker.cashflow
        
        if financials is None or financials.empty:
            return None, "Likely invalid ticker or no financial data available."
            
        # Get at most 5 recent years
        dates = financials.columns
        if len(dates) > 5:
            dates = dates[:5]
        
        data = {}
        
        for date in dates:
            # Helper to safely get value from dataframe
            def get_val(df, keys):
                for k in keys:
                    if k in df.index:
                        return df.loc[k, date]
                return np.nan

            year_str = date.strftime('%Y')
            
            # 1. Annual Sales (Revenue)
            revenue = get_val(financials, ['Total Revenue', 'Revenue', 'Total Sales'])
            
            # 2. Profit & Loss (Net Income)
            net_income = get_val(financials, ['Net Income', 'Net Income Common Stockholders'])
            
            # 3. Free Cash Flow
            fcf = get_val(cashflow, ['Free Cash Flow'])
            if pd.isna(fcf):
                # Calculate if not explicitly present: Operating Cash Flow - CapEx
                ocf = get_val(cashflow, ['Operating Cash Flow', 'Total Cash From Operating Activities'])
                capex = get_val(cashflow, ['Capital Expenditure', 'Capital Expenditures'])
                if not pd.isna(ocf) and not pd.isna(capex):
                    fcf = ocf + capex # CapEx is usually negative in cashflow statement
            
            # 4. ROCE (Return on Capital Employed)
            # EBIT / (Total Assets - Current Liabilities)
            ebit = get_val(financials, ['EBIT', 'Net Income']) # Fallback to Net Income if EBIT missing is rough but okay for simple fallback
            # Try to calculate EBIT better if missing
            if pd.isna(ebit) and not pd.isna(net_income):
                 tax = get_val(financials, ['Tax Provision', 'Income Tax Expense'])
                 interest = get_val(financials, ['Interest Expense'])
                 ebit = net_income + (0 if pd.isna(tax) else tax) + (0 if pd.isna(interest) else interest)
            
            total_assets = get_val(balance_sheet, ['Total Assets'])
            current_liabilities = get_val(balance_sheet, ['Total Current Liabilities'])
            
            roce = np.nan
            if not pd.isna(ebit) and not pd.isna(total_assets) and not pd.isna(current_liabilities):
                capital_employed = total_assets - current_liabilities
                if capital_employed != 0:
                    roce = (ebit / capital_employed) * 100
            
            data[year_str] = {
                'Revenue': revenue,
                'Net Income': net_income,
                'ROCE (%)': roce,
                'Free Cash Flow': fcf
            }
            
        # Create DataFrame
        # Rows: Metrics, Cols: Years
        df = pd.DataFrame(data)
        
        # Drop columns where all data is NaN (optional, but keeps it clean)
        df = df.dropna(axis=1, how='all')
        
        return df, None

    except Exception as e:
        return None, str(e)

def analyze_investment(df):
    """
    Analyzes the dataframe to provide investment logic.
    Assumes df columns are years sorted descending (newest first).
    """
    reasons = []
    score = 0
    
    # 1. ROCE Analysis
    if 'ROCE (%)' in df.index:
        roce_series = df.loc['ROCE (%)']
        recent_roce = roce_series.iloc[0] if len(roce_series) > 0 else 0
        avg_roce = roce_series.mean()
        
        if avg_roce > 15:
            score += 2
            reasons.append(f"✅ **High ROCE**: Average ROCE of {avg_roce:.1f}% is robust (target > 15%).")
        elif avg_roce > 10:
            score += 1
            reasons.append(f"⚖️ **Moderate ROCE**: Average ROCE is {avg_roce:.1f}%.")
        else:
            score -= 1
            reasons.append(f"❌ **Low ROCE**: Average ROCE of {avg_roce:.1f}% is below desired levels.")
            
        if recent_roce < avg_roce * 0.8:
            reasons.append("⚠️ **Trend Warning**: Recent ROCE is significantly lower than average.")

    # 2. Revenue Trend
    if 'Revenue' in df.index:
        rev_series = df.loc['Revenue']
        # Check growth: Newest vs Oldest
        if len(rev_series) > 1:
            growth = (rev_series.iloc[0] - rev_series.iloc[-1]) / abs(rev_series.iloc[-1]) if rev_series.iloc[-1] != 0 else 0
            if growth > 0.20: # 20% growth over period
                score += 2
                reasons.append(f"✅ **Strong Growth**: Revenue grew by {growth*100:.1f}% over the period.")
            elif growth > 0:
                score += 1
                reasons.append(f"✅ **Growth**: Positive revenue growth of {growth*100:.1f}%.")
            else:
                score -= 2
                reasons.append(f"❌ **Revenue Decline**: Revenue shrunk by {abs(growth)*100:.1f}%.")

    # 3. Free Cash Flow Analysis
    if 'Free Cash Flow' in df.index:
        fcf_series = df.loc['Free Cash Flow']
        positive_years = (fcf_series > 0).sum()
        if positive_years == len(fcf_series):
            score += 1
            reasons.append("✅ **Cash Cow**: Consistently positive Free Cash Flow.")
        elif fcf_series.iloc[0] < 0:
            score -= 1
            reasons.append("❌ **Cash Burn**: Most recent Free Cash Flow is negative.")

    # Recommendation
    if score >= 4:
        recommendation = "BUY"
    elif score >= 1:
        recommendation = "HOLD"
    else:
        recommendation = "AVOID"  
        
    return recommendation, reasons
