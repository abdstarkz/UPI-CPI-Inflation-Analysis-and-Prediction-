import pandas as pd
import numpy as np
from thefuzz import process, fuzz

class DataProcessor:
    def __init__(self, cpi_path, upi_path=None, state_cpi_path=None, state_upi_path=None, product_cpi_path=None, state_inflation_path=None):
        print("DataProcessor: Initializing...")
        """Initialize with CSV file paths"""
        try:
            self.cpi_df = pd.read_csv(cpi_path)
            print(f"DataProcessor: Loaded CPI data from {cpi_path}")
            self.upi_df = pd.read_csv(upi_path) if upi_path else None
            if upi_path:
                print(f"DataProcessor: Loaded UPI data from {upi_path}")
            self.state_cpi_df = pd.read_csv(state_cpi_path) if state_cpi_path else None
            if state_cpi_path:
                print(f"DataProcessor: Loaded State CPI data from {state_cpi_path}")
            self.state_upi_df = pd.read_csv(state_upi_path) if state_upi_path else None
            if state_upi_path:
                print(f"DataProcessor: Loaded State UPI data from {state_upi_path}")
            self.product_cpi_df = pd.read_csv(product_cpi_path) if product_cpi_path else None
            if product_cpi_path:
                print(f"DataProcessor: Loaded Product CPI data from {product_cpi_path}")
            self.state_inflation_df = pd.read_csv(state_inflation_path) if state_inflation_path else None
            if state_inflation_path:
                print(f"DataProcessor: Loaded State Inflation data from {state_inflation_path}")
            
            # State mapping dictionary
            self.state_name_mapping = {
                'Andhra Pradesh': 'Andhra Pradesh', 'Arunachal Pradesh': 'Arunachal Pradesh', 'Assam': 'Assam',
                'Bihar': 'Bihar', 'Chhattisgarh': 'Chhattisgarh', 'Goa': 'Goa', 'Gujarat': 'Gujarat',
                'Haryana': 'Haryana', 'Himachal Pradesh': 'Himachal Pradesh', 'Jharkhand': 'Jharkhand',
                'Karnataka': 'Karnataka', 'Kerala': 'Kerala', 'Madhya Pradesh': 'Madhya Pradesh',
                'Maharashtra': 'Maharashtra', 'Manipur': 'Manipur', 'Meghalaya': 'Meghalaya', 'Mizoram': 'Mizoram',
                'Nagaland': 'Nagaland', 'Odisha': 'Odisha', 'Orissa': 'Odisha', 'Punjab': 'Punjab',
                'Rajasthan': 'Rajasthan', 'Sikkim': 'Sikkim', 'Tamil Nadu': 'Tamil Nadu', 'Telangana': 'Telangana',
                'Tripura': 'Tripura', 'Uttar Pradesh': 'Uttar Pradesh', 'Uttarakhand': 'Uttarakhand',
                'West Bengal': 'West Bengal', 'Andaman and Nicobar Islands': 'Andaman and Nicobar Islands',
                'Chandigarh': 'Chandigarh', 'Dadra and Nagar Haveli': 'Dadra and Nagar Haveli and Daman and Diu',
                'Daman and Diu': 'Dadra and Nagar Haveli and Daman and Diu',
                'Dadra and Nagar Haveli and Daman and Diu': 'Dadra and Nagar Haveli and Daman and Diu',
                'Delhi': 'Delhi', 'Jammu and Kashmir': 'Jammu and Kashmir', 'Lakshadweep': 'Lakshadweep',
                'Puducherry': 'Puducherry', 'Ladakh': 'Ladakh'
            }
        except FileNotFoundError as e:
            print(f"Error loading data: {e}")
            self.cpi_df = self.upi_df = self.state_cpi_df = self.state_upi_df = self.product_cpi_df = self.state_inflation_df = pd.DataFrame()
        except Exception as e:
            print(f"An unexpected error occurred while loading data: {e}")
            self.cpi_df = self.upi_df = self.state_cpi_df = self.state_upi_df = self.product_cpi_df = self.state_inflation_df = pd.DataFrame()

    # --- CPI Cleaning ---
    def clean_cpi_data(self):
        print("DataProcessor: Cleaning CPI data...")
        if self.cpi_df.empty:
            print("CPI DataFrame is empty, skipping cleaning.")
            return self.cpi_df

        self.cpi_df = self.cpi_df.rename(columns={'Combined_CPI': 'CPI_Index'})
        required_cols = ['Year', 'Month', 'CPI_Index']
        if not all(col in self.cpi_df.columns for col in required_cols):
            print(f"Missing required columns in CPI data. Expected: {required_cols}")
            return self.cpi_df

        self.cpi_df['Date'] = pd.to_datetime(self.cpi_df['Year'].astype(str) + '-' + self.cpi_df['Month'], format='%Y-%B')
        self.cpi_df = self.cpi_df.ffill().sort_values('Date')
        self.cpi_df = self.calculate_rate_of_change_from_base(self.cpi_df, 'CPI_Index', base_value=150)
        self.cpi_df['Inflation_Rate'] = self.cpi_df['CPI_Index'].pct_change(12) * 100
        self.cpi_df['Inflation_Rate'] = self.cpi_df['Inflation_Rate'].fillna(0)
        self.cpi_df['State'] = 'All India'  # Add State column for consistency
        return self.cpi_df

    def calculate_inflation_rate(self, df, cpi_column, fill_value=0):
        """Calculate inflation rate based on CPI data"""
        if df[cpi_column].min() <= 0:
            print(f"Warning: Non-positive values found in {cpi_column}.")
        df['Inflation_Rate'] = df.groupby('State')[cpi_column].pct_change(1) * 100
        df['Inflation_Rate'] = df['Inflation_Rate'].fillna(fill_value)
        return df

    def calculate_growth_rate(self, df, value_column, fill_value=0):
        """Calculate month-over-month growth rate"""
        print(f"DEBUG: Calculating growth rate for {value_column}")
        if df[value_column].min() <= 0:
            df[value_column] = df[value_column].apply(lambda x: x if x > 0 else np.nan)
        df['Growth_Rate'] = df.groupby('State')[value_column].pct_change() * 100
        df['Growth_Rate'] = df['Growth_Rate'].fillna(fill_value)
        return df

    def calculate_rate_of_change_from_base(self, df, value_column, base_value):
        """Calculates the rate of change from a base value"""
        df['Rate_of_Change_from_Base'] = ((df[value_column] - base_value) / base_value) * 100
        return df

    def calculate_rate_of_change(self, df, column, period=1):
        """Calculate the rate of change for a given column over a specified period"""
        df[f'{column}_Rate_of_Change_{period}'] = df.groupby('State')[column].pct_change(period) * 100
        df[f'{column}_Rate_of_Change_{period}'] = df[f'{column}_Rate_of_Change_{period}'].fillna(0)
        return df

    def validate_states(self, df, state_column):
        """Validates and fuzzy matches state names in a DataFrame"""
        valid_states = [
            'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh', 'Goa', 'Gujarat',
            'Haryana', 'Himachal Pradesh', 'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh',
            'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab',
            'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh',
            'Uttarakhand', 'West Bengal', 'Andaman and Nicobar Islands', 'Chandigarh',
            'Dadra and Nagar Haveli and Daman and Diu', 'Delhi', 'Jammu and Kashmir', 'Lakshadweep',
            'Puducherry', 'Ladakh'
        ]

        df_states = df[state_column].unique()
        invalid_states = []
        matched_states = {}

        for state in df_states:
            match, score = process.extractOne(state, valid_states, scorer=fuzz.ratio)
            if score >= 80:
                matched_states[state] = match
            else:
                invalid_states.append(state)
                print(f"Warning: State '{state}' not recognized and could not be fuzzy matched.")

        df[state_column] = df[state_column].map(matched_states)
        df.dropna(subset=[state_column], inplace=True)

        return df, invalid_states

    # --- UPI Data ---
    def clean_upi_data(self):
        print("DataProcessor: Cleaning UPI data...")
        if self.upi_df is None or self.upi_df.empty:
            print("UPI DataFrame is empty or None, skipping cleaning.")
            return None

        self.upi_df['Year'] = pd.to_datetime(self.upi_df['Month'], format='%b-%y').dt.year
        self.upi_df['Month'] = pd.to_datetime(self.upi_df['Month'], format='%b-%y').dt.strftime('%B')
        self.upi_df.rename(columns={'Value': 'Transaction_Value_Billions', 'Avg_Daily_Value': 'Transaction_Volume_Millions'}, inplace=True)
        self.upi_df['Transaction_Value_Billions'] = pd.to_numeric(self.upi_df['Transaction_Value_Billions'], errors='coerce')
        self.upi_df['Transaction_Volume_Millions'] = pd.to_numeric(self.upi_df['Transaction_Volume_Millions'], errors='coerce')
        self.upi_df.dropna(subset=['Transaction_Value_Billions', 'Transaction_Volume_Millions'], inplace=True)
        self.upi_df['Date'] = pd.to_datetime(self.upi_df['Year'].astype(str) + '-' + self.upi_df['Month'], format='%Y-%B')
        self.upi_df = self.upi_df.sort_values('Date')
        self.upi_df['State'] = 'All India'
        self.upi_df = self.calculate_growth_rate(self.upi_df, 'Transaction_Volume_Millions', fill_value=0)
        return self.upi_df

    # --- State CPI Data ---
    def clean_state_cpi_data(self):
        print("DataProcessor: Cleaning State CPI data...")
        if self.state_cpi_df is None or self.state_cpi_df.empty:
            print("State CPI DataFrame is empty or None, skipping cleaning.")
            return None

        if 'Combined_CPI' in self.state_cpi_df.columns:
            self.state_cpi_df.rename(columns={'Combined_CPI': 'CPI_Index'}, inplace=True)

        required_cols = ['Year', 'Month', 'CPI_Index', 'State']
        if not all(col in self.state_cpi_df.columns for col in required_cols):
            print(f"Missing required columns in State CPI data. Expected: {required_cols}")
            return self.state_cpi_df

        self.state_cpi_df['State'] = self.state_cpi_df['State'].replace(self.state_name_mapping)
        self.state_cpi_df, _ = self.validate_states(self.state_cpi_df, 'State')
        self.state_cpi_df['Date'] = pd.to_datetime(self.state_cpi_df['Year'].astype(str) + '-' + self.state_cpi_df['Month'], format='%Y-%B')
        self.state_cpi_df = self.state_cpi_df.ffill().sort_values('Date')
        self.state_cpi_df = self.calculate_inflation_rate(self.state_cpi_df, 'CPI_Index', fill_value=0)
        self.state_cpi_df = self.calculate_cost_of_living(self.state_cpi_df, self.upi_df)
        return self.state_cpi_df

    # --- Product CPI Data ---
    def clean_product_cpi_data(self, product_cpi_df):
        print("DataProcessor: Cleaning Product CPI data...")
        if product_cpi_df is None or product_cpi_df.empty:
            print("Product CPI DataFrame is empty or None, skipping cleaning.")
            return pd.DataFrame()

        product_cpi_df['Date'] = pd.to_datetime(product_cpi_df['Year'].astype(str) + '-' + product_cpi_df['Month'], format='%Y-%B')
        id_vars = ['Year', 'Month', 'Date']
        value_vars = [col for col in product_cpi_df.columns if col not in id_vars]
        product_cpi_df = product_cpi_df.melt(id_vars=id_vars, value_vars=value_vars, var_name='Product', value_name='CPI_Index')
        product_cpi_df['CPI_Index'] = pd.to_numeric(product_cpi_df['CPI_Index'], errors='coerce')
        product_cpi_df.dropna(subset=['CPI_Index'], inplace=True)
        product_cpi_df = product_cpi_df.ffill().sort_values('Date')
        product_cpi_df['Inflation_Rate'] = product_cpi_df.groupby('Product')['CPI_Index'].pct_change(12) * 100
        return product_cpi_df

    # --- State UPI Data ---
    def clean_state_upi_data(self):
        print("DataProcessor: Cleaning State UPI data...")
        if self.state_upi_df is None or self.state_upi_df.empty:
            print("State UPI DataFrame is empty or None, skipping cleaning.")
            return None

        # Melt the DataFrame to transform month columns into rows
        self.state_upi_df = self.state_upi_df.melt(
            id_vars=['State'],
            var_name='Month_Year',
            value_name='Transaction_Value_Billions'
        )

        # Extract Month and Year from 'Month_Year' column
        self.state_upi_df['Month'] = self.state_upi_df['Month_Year'].apply(lambda x: x.split('-')[0])
        self.state_upi_df['Year'] = self.state_upi_df['Month_Year'].apply(lambda x: '20' + x.split('-')[1]).astype(int)
        
        # Convert to numeric
        self.state_upi_df['Transaction_Value_Billions'] = pd.to_numeric(self.state_upi_df['Transaction_Value_Billions'], errors='coerce')
        
        # Calculate Transaction_Volume_Millions from value (assuming avg 1000 INR per transaction)
        self.state_upi_df['Transaction_Volume_Millions'] = (self.state_upi_df['Transaction_Value_Billions'] * 1000000) / 1000
        
        # Drop NaN values
        self.state_upi_df.dropna(subset=['Transaction_Value_Billions'], inplace=True)

        # Validate state names
        self.state_upi_df['State'] = self.state_upi_df['State'].replace(self.state_name_mapping)
        self.state_upi_df, _ = self.validate_states(self.state_upi_df, 'State')
        
        # Create date and sort
        self.state_upi_df['Date'] = pd.to_datetime(
            self.state_upi_df['Year'].astype(str) + '-' + self.state_upi_df['Month'], format='%Y-%b'
        )
        self.state_upi_df = self.state_upi_df.sort_values(['State', 'Date'])
        
        # Calculate growth rate
        self.state_upi_df = self.calculate_growth_rate(
            self.state_upi_df, 'Transaction_Value_Billions', fill_value=0
        )
        return self.state_upi_df

    # --- State Inflation Data ---
    def clean_state_inflation_data(self, state_inflation_df):
        print("DataProcessor: Cleaning State Inflation data...")
        if state_inflation_df is None or state_inflation_df.empty:
            print("State Inflation DataFrame is empty or None, skipping cleaning.")
            return pd.DataFrame()

        # Identify year columns
        year_cols = [col for col in state_inflation_df.columns if str(col).isdigit() and len(str(col)) == 4]
        if not year_cols:
            print("No year columns found in State Inflation data for melting.")
            return pd.DataFrame()

        id_vars = [col for col in state_inflation_df.columns if col not in year_cols]
        state_inflation_df_melted = state_inflation_df.melt(
            id_vars=id_vars,
            value_vars=year_cols,
            var_name='Year',
            value_name='Inflation_Rate'
        )

        state_inflation_df_melted = state_inflation_df_melted.rename(columns={'State/UT': 'State'})
        state_inflation_df_melted['Year'] = pd.to_numeric(state_inflation_df_melted['Year'])
        state_inflation_df_melted['Date'] = pd.to_datetime(state_inflation_df_melted['Year'].astype(str) + '-01-01')
        state_inflation_df_melted['Inflation_Rate'] = pd.to_numeric(state_inflation_df_melted['Inflation_Rate'], errors='coerce')
        state_inflation_df_melted.dropna(subset=['Inflation_Rate'], inplace=True)
        state_inflation_df_melted.sort_values(by=['State', 'Date'], inplace=True)

        return state_inflation_df_melted

    def calculate_cost_of_living(self, cpi_df, upi_df):
        """Categorize cost of living levels based on CPI Index"""
        if cpi_df is None or cpi_df.empty:
            print("No CPI data provided for cost of living calculation.")
            return cpi_df
        cpi_df['Cost_of_Living_Category'] = pd.cut(
            cpi_df['CPI_Index'],
            bins=[0, 120, 180, np.inf],
            labels=['Low', 'Medium', 'High'],
            right=False
        )
        return cpi_df

    def get_state_comparison(self, df, year, metric):
        """Compare states for a specific year and metric"""
        print(f"DataProcessor: Getting state comparison for year {year} and metric {metric}...")
        if df is None or df.empty:
            print("DataFrame is empty or None, cannot perform comparison.")
            return pd.DataFrame()

        comparison_df = df[df['Year'] == year].copy()

        if metric not in comparison_df.columns:
            print(f"Metric '{metric}' not found in DataFrame.")
            return pd.DataFrame()
        comparison_df[metric] = pd.to_numeric(comparison_df[metric], errors='coerce')
        comparison_df.dropna(subset=[metric], inplace=True)

        state_comparison = comparison_df.groupby('State')[metric].mean().sort_values(ascending=False).reset_index()

        return state_comparison

    def calculate_yearly_stats(self, df, value_column):
        """Calculate yearly statistics"""
        yearly = df.groupby(['Year', 'State']).agg({
            value_column: ['mean', 'min', 'max', 'std']
        }).reset_index()
        return yearly
    
    def calculate_yoy_growth(self, df, metric):
        """Calculate Year-over-Year growth"""
        df = df.sort_values('Date')
        df[f'{metric}_YoY'] = df.groupby('State')[metric].pct_change(12) * 100
        return df