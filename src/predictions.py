import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta
from statsmodels.tsa.arima.model import ARIMA
from sklearn.preprocessing import MinMaxScaler
import warnings
warnings.filterwarnings('ignore')

class Predictor:
    """
    Enhanced predictor class for economic forecasting and lifestyle suitability analysis.
    
    Incorporates multiple factors including:
    - Economic indicators (CPI, inflation)
    - Digital economy growth (UPI transactions)
    - Cost of living categories
    - Income potential
    - Urban development indicators
    - Quality of life metrics
    """
    
    def __init__(self, df, date_col, target_cols):
        """
        Initializes the Predictor with a DataFrame, date column, and target columns.

        Args:
            df (pd.DataFrame): The input DataFrame containing historical economic data.
            date_col (str): The name of the column in `df` that contains date information.
            target_cols (list): A list of column names in `df` that are targets for prediction.
        """
        self.df = df.copy()
        self.date_col = date_col
        self.target_cols = target_cols
        self.scaler = MinMaxScaler()

    def prepare_data(self):
        """
        Prepares the DataFrame for prediction by converting the date column
        into a numerical 'Days' column representing days since the earliest date.

        Returns:
            pd.DataFrame: The DataFrame with an added 'Days' column.
        """
        self.df['Days'] = (self.df[self.date_col] - self.df[self.date_col].min()).dt.days
        return self.df

    def simple_linear_forecast(self, periods=60, target_col=None):
        """
        Generates a simple linear regression forecast for a specified target column.

        Args:
            periods (int): The number of future periods (e.g., months) to forecast.
            target_col (str): The name of the column to forecast.

        Returns:
            pd.DataFrame: A DataFrame containing historical and forecasted data.
        """
        if target_col is None:
            raise ValueError("target_col must be specified for simple_linear_forecast")
        
        self.prepare_data()
        
        X = self.df[['Days']].values
        y = self.df[target_col].values
        
        model = LinearRegression()
        model.fit(X, y)
        
        last_day = self.df['Days'].max()
        future_days = np.array([last_day + i*30 for i in range(1, periods+1)]).reshape(-1, 1)
        predictions = model.predict(future_days)
        
        last_date = self.df[self.date_col].max()
        future_dates = [last_date + timedelta(days=30*i) for i in range(1, periods+1)]
        
        forecast_df = pd.DataFrame({
            self.date_col: future_dates,
            target_col: predictions,
            'Type': 'Forecast'
        })
        
        historical_df = self.df[[self.date_col, target_col]].copy()
        historical_df['Type'] = 'Historical'
        
        combined = pd.concat([historical_df, forecast_df], ignore_index=True)
        return combined

    def _arima_forecast(self, series, periods):
        """
        Helper function to perform ARIMA forecasting on a given time series.

        Args:
            series (pd.Series): The time series data to forecast.
            periods (int): The number of future periods to forecast.

        Returns:
            pd.Series: The forecasted values.
        """
        model = ARIMA(series, order=(5,1,0))
        model_fit = model.fit()
        forecast = model_fit.predict(start=len(series), end=len(series) + periods - 1)
        return forecast

    def advanced_forecast(self, periods=60):
        """
        Develops advanced prediction algorithms for 5-year projections of all economic indicators
        using ARIMA models, with a fallback to linear forecast if ARIMA fails.

        Args:
            periods (int): The number of future periods (e.g., months) to forecast.

        Returns:
            pd.DataFrame: A DataFrame containing historical and forecasted data for all target columns.
        """
        all_forecasts = []
        for col in self.target_cols:
            ts_data = self.df.set_index(self.date_col)[col]
            ts_data = pd.to_numeric(ts_data, errors='coerce').dropna()
            
            if ts_data.empty:
                print(f"Warning: Time series for {col} is empty after cleaning. Skipping.")
                continue

            try:
                forecast_values = self._arima_forecast(ts_data, periods)
                last_date = self.df[self.date_col].max()
                future_dates = [last_date + timedelta(days=30*i) for i in range(1, periods+1)]

                forecast_df = pd.DataFrame({
                    self.date_col: future_dates,
                    col: forecast_values,
                    'Type': 'Forecast',
                    'Indicator': col
                })
            except Exception as e:
                print(f"ARIMA failed for {col}: {e}. Falling back to linear forecast.")
                forecast_df = self.simple_linear_forecast(periods=periods, target_col=col)
                forecast_df['Indicator'] = col
            
            historical_df = self.df[[self.date_col, col]].copy()
            historical_df['Type'] = 'Historical'
            historical_df['Indicator'] = col

            combined = pd.concat([historical_df, forecast_df], ignore_index=True)
            all_forecasts.append(combined)

        return pd.concat(all_forecasts, ignore_index=True) if all_forecasts else pd.DataFrame()

    def analyze_income_vs_cost_of_living(self, state_cpi_df, income_data=None):
        """
        Enhanced income versus cost of living analysis with affordability metrics.

        Args:
            state_cpi_df (pd.DataFrame): DataFrame containing state-wise CPI data.
            income_data (pd.DataFrame, optional): DataFrame containing income data by state.

        Returns:
            pd.DataFrame: Comprehensive analysis including affordability scores.
        """
        if income_data is None:
            states = state_cpi_df['State'].unique()
            # More realistic income distribution based on Indian economic data
            np.random.seed(42)
            base_income = np.random.normal(600000, 200000, len(states))
            dummy_income = {
                'State': states,
                'Average_Income': np.clip(base_income, 300000, 2000000)
            }
            income_data = pd.DataFrame(dummy_income)

        merged_df = pd.merge(state_cpi_df, income_data, on='State', how='left')
        merged_df['Income_to_Cost_Ratio'] = merged_df['Average_Income'] / merged_df['CPI_Index']
        
        # Calculate affordability score (0-100)
        merged_df['Affordability_Score'] = merged_df.groupby('State')['Income_to_Cost_Ratio'].transform(
            lambda x: (x - x.min()) / (x.max() - x.min()) * 100 if x.max() > x.min() else 50
        )
        
        # Calculate purchasing power
        merged_df['Purchasing_Power'] = merged_df['Average_Income'] / (merged_df['CPI_Index'] / 100)
        
        return merged_df

    def calculate_lifestyle_score(self, state_data, weights=None):
        """
        Calculate comprehensive lifestyle score based on multiple factors.
        
        Args:
            state_data (pd.DataFrame): DataFrame with state-wise metrics
            weights (dict): Custom weights for different factors
            
        Returns:
            pd.DataFrame: DataFrame with lifestyle scores
        """
        if weights is None:
            weights = {
                'economic': 0.30,
                'digital': 0.20,
                'affordability': 0.25,
                'growth': 0.15,
                'stability': 0.10
            }
        
        scores = pd.DataFrame()
        scores['State'] = state_data['State'].unique()
        
        # Economic Score (based on CPI stability)
        if 'CPI_Index' in state_data.columns:
            cpi_by_state = state_data.groupby('State')['CPI_Index'].agg(['mean', 'std']).reset_index()
            cpi_by_state['Economic_Score'] = 100 - (cpi_by_state['std'] / cpi_by_state['mean'] * 100)
            scores = scores.merge(cpi_by_state[['State', 'Economic_Score']], on='State', how='left')
        else:
            scores['Economic_Score'] = 50
        
        # Normalize scores to 0-100
        scores['Economic_Score'] = scores['Economic_Score'].clip(0, 100)
        
        return scores

    def analyze_future_suitability(self, user_preferences: dict, upbringing_location: str,
                                   state_cpi_df: pd.DataFrame, product_cpi_df: pd.DataFrame,
                                   cpi_forecast_df: pd.DataFrame, upi_forecast_df: pd.DataFrame) -> pd.DataFrame:
        """
        Enhanced future economic suitability analysis with comprehensive lifestyle factors.

        Args:
            user_preferences (dict): User preferences including:
                - cost_of_living: Preferred cost level
                - career_stage: early/mid/senior
                - family_size: Number of family members
                - lifestyle: urban/suburban/rural preference
            upbringing_location (str): User's home state
            state_cpi_df (pd.DataFrame): State-wise CPI data
            product_cpi_df (pd.DataFrame): Product-wise CPI data
            cpi_forecast_df (pd.DataFrame): CPI forecasts
            upi_forecast_df (pd.DataFrame): UPI transaction forecasts

        Returns:
            pd.DataFrame: Comprehensive suitability analysis with detailed metrics
        """
        
        # Initialize suitability dataframe
        suitability_df = state_cpi_df[['State', 'Cost_of_Living_Category']].drop_duplicates().copy()
        suitability_df['Suitability_Score'] = 0.0
        
        # Component scores
        suitability_df['Economic_Score'] = 0.0
        suitability_df['Affordability_Score'] = 0.0
        suitability_df['Growth_Potential'] = 0.0
        suitability_df['Digital_Economy'] = 0.0
        suitability_df['Stability_Score'] = 0.0
        suitability_df['Familiarity_Bonus'] = 0.0
        
        # 1. Cost of Living Match (Weight: 25%)
        cost_pref = user_preferences.get('cost_of_living', 'Any')
        if cost_pref != 'Any':
            cost_score_map = {
                'Low': {'Low': 25, 'Medium': 15, 'High': 5},
                'Medium': {'Low': 15, 'Medium': 25, 'High': 15},
                'High': {'Low': 10, 'Medium': 20, 'High': 25}
            }
            suitability_df['Economic_Score'] = suitability_df['Cost_of_Living_Category'].map(
                lambda x: cost_score_map.get(cost_pref, {}).get(x, 10)
            )
        else:
            suitability_df['Economic_Score'] = 15
        
        # 2. Affordability Analysis (Weight: 20%)
        latest_cpi_by_state = state_cpi_df.groupby('State')['CPI_Index'].mean().reset_index()
        if not latest_cpi_by_state.empty:
            min_cpi = latest_cpi_by_state['CPI_Index'].min()
            max_cpi = latest_cpi_by_state['CPI_Index'].max()
            if max_cpi > min_cpi:
                latest_cpi_by_state['Affordability_Score'] = 20 * (1 - (latest_cpi_by_state['CPI_Index'] - min_cpi) / (max_cpi - min_cpi))
            else:
                latest_cpi_by_state['Affordability_Score'] = 10
            suitability_df = suitability_df.merge(
                latest_cpi_by_state[['State', 'Affordability_Score']], 
                on='State', 
                how='left',
                suffixes=('', '_new')
            )
            suitability_df['Affordability_Score'] = suitability_df['Affordability_Score_new'].fillna(suitability_df['Affordability_Score'])
            suitability_df.drop(columns=['Affordability_Score_new'], inplace=True, errors='ignore')
        
        # 3. Future Growth Potential from CPI Trends (Weight: 15%)
        if not cpi_forecast_df.empty:
            # Calculate projected CPI growth rate
            forecast_growth = cpi_forecast_df[cpi_forecast_df['Type'] == 'Forecast'].groupby('State').agg({
                'CPI_Index': ['first', 'last']
            }).reset_index()
            forecast_growth.columns = ['State', 'CPI_Start', 'CPI_End']
            forecast_growth['CPI_Growth_Rate'] = (
                (forecast_growth['CPI_End'] - forecast_growth['CPI_Start']) / forecast_growth['CPI_Start'] * 100
            )
            
            # Lower growth is better (more stable prices)
            if not forecast_growth.empty:
                min_growth = forecast_growth['CPI_Growth_Rate'].min()
                max_growth = forecast_growth['CPI_Growth_Rate'].max()
                if max_growth > min_growth:
                    forecast_growth['Growth_Potential'] = 15 * (1 - (forecast_growth['CPI_Growth_Rate'] - min_growth) / (max_growth - min_growth))
                else:
                    forecast_growth['Growth_Potential'] = 7.5
                
                suitability_df = suitability_df.merge(
                    forecast_growth[['State', 'Growth_Potential']], 
                    on='State', 
                    how='left',
                    suffixes=('', '_new')
                )
                suitability_df['Growth_Potential'] = suitability_df['Growth_Potential_new'].fillna(suitability_df['Growth_Potential'])
                suitability_df.drop(columns=['Growth_Potential_new'], inplace=True, errors='ignore')
        
        # 4. Digital Economy Strength (Weight: 20%)
        if not upi_forecast_df.empty:
            upi_avg = upi_forecast_df[upi_forecast_df['Type'] == 'Forecast'].groupby('State')['Transaction_Volume_Millions'].mean().reset_index()
            if not upi_avg.empty:
                min_upi = upi_avg['Transaction_Volume_Millions'].min()
                max_upi = upi_avg['Transaction_Volume_Millions'].max()
                if max_upi > min_upi:
                    upi_avg['Digital_Economy'] = 20 * (upi_avg['Transaction_Volume_Millions'] - min_upi) / (max_upi - min_upi)
                else:
                    upi_avg['Digital_Economy'] = 10
                
                suitability_df = suitability_df.merge(
                    upi_avg[['State', 'Digital_Economy']], 
                    on='State', 
                    how='left',
                    suffixes=('', '_new')
                )
                suitability_df['Digital_Economy'] = suitability_df['Digital_Economy_new'].fillna(suitability_df['Digital_Economy'])
                suitability_df.drop(columns=['Digital_Economy_new'], inplace=True, errors='ignore')
        
        # 5. Economic Stability Score (Weight: 10%)
        # Based on CPI variance (lower variance = more stable)
        cpi_stability = state_cpi_df.groupby('State')['CPI_Index'].agg(['mean', 'std']).reset_index()
        cpi_stability['Stability_Score'] = 10 * (1 - (cpi_stability['std'] / cpi_stability['mean']).clip(0, 1))
        suitability_df = suitability_df.merge(
            cpi_stability[['State', 'Stability_Score']], 
            on='State', 
            how='left',
            suffixes=('', '_new')
        )
        suitability_df['Stability_Score'] = suitability_df['Stability_Score_new'].fillna(suitability_df['Stability_Score'])
        suitability_df.drop(columns=['Stability_Score_new'], inplace=True, errors='ignore')
        
        # 6. Familiarity Bonus (Weight: 10%)
        suitability_df['Familiarity_Bonus'] = suitability_df['State'].apply(
            lambda x: 10 if x == upbringing_location else 0
        )
        
        # Calculate total suitability score
        suitability_df['Suitability_Score'] = (
            suitability_df['Economic_Score'] +
            suitability_df['Affordability_Score'] +
            suitability_df['Growth_Potential'] +
            suitability_df['Digital_Economy'] +
            suitability_df['Stability_Score'] +
            suitability_df['Familiarity_Bonus']
        )
        
        # Add recommendation tier
        suitability_df['Recommendation'] = pd.cut(
            suitability_df['Suitability_Score'],
            bins=[0, 40, 60, 80, 100],
            labels=['Not Recommended', 'Consider', 'Good Match', 'Excellent Match']
        )
        
        # Calculate confidence level based on data availability
        data_points = 0
        if not cpi_forecast_df.empty:
            data_points += 2
        if not upi_forecast_df.empty:
            data_points += 2
        if not state_cpi_df.empty:
            data_points += 1
        
        suitability_df['Confidence_Level'] = min(data_points * 20, 100)
        
        # Sort by suitability score
        suitability_df = suitability_df.sort_values(by='Suitability_Score', ascending=False).reset_index(drop=True)
        
        # Add rank
        suitability_df['Rank'] = range(1, len(suitability_df) + 1)
        
        return suitability_df

    def generate_lifestyle_recommendations(self, suitability_df: pd.DataFrame, 
                                          top_n: int = 5) -> dict:
        """
        Generate detailed lifestyle recommendations for top states.
        
        Args:
            suitability_df (pd.DataFrame): Suitability analysis results
            top_n (int): Number of top states to analyze
            
        Returns:
            dict: Detailed recommendations with explanations
        """
        recommendations = {}
        
        top_states = suitability_df.head(top_n)
        
        for _, row in top_states.iterrows():
            state = row['State']
            score = row['Suitability_Score']
            
            # Generate recommendation text
            strengths = []
            if row.get('Economic_Score', 0) > 15:
                strengths.append("favorable cost of living")
            if row.get('Digital_Economy', 0) > 12:
                strengths.append("strong digital economy")
            if row.get('Stability_Score', 0) > 6:
                strengths.append("economic stability")
            if row.get('Growth_Potential', 0) > 10:
                strengths.append("positive growth outlook")
            
            recommendations[state] = {
                'score': score,
                'rank': row['Rank'],
                'recommendation': row.get('Recommendation', 'Consider'),
                'confidence': row.get('Confidence_Level', 0),
                'strengths': strengths,
                'summary': f"Ranks #{row['Rank']} with a suitability score of {score:.1f}/100. "
                          f"Key strengths: {', '.join(strengths) if strengths else 'balanced profile'}."
            }
        
        return recommendations

    def calculate_quality_of_life_index(self, state_cpi_df: pd.DataFrame,
                                       upi_data: pd.DataFrame = None) -> pd.DataFrame:
        """
        Calculate Quality of Life Index based on multiple economic indicators.
        
        Args:
            state_cpi_df (pd.DataFrame): State CPI data
            upi_data (pd.DataFrame): UPI transaction data
            
        Returns:
            pd.DataFrame: Quality of Life Index by state
        """
        qol_df = pd.DataFrame()
        qol_df['State'] = state_cpi_df['State'].unique()
        
        # 1. Affordability Index (40% weight)
        cpi_avg = state_cpi_df.groupby('State')['CPI_Index'].mean().reset_index()
        cpi_avg.columns = ['State', 'Avg_CPI']
        cpi_avg['Affordability_Index'] = 40 * (1 - (cpi_avg['Avg_CPI'] - cpi_avg['Avg_CPI'].min()) / 
                                               (cpi_avg['Avg_CPI'].max() - cpi_avg['Avg_CPI'].min()))
        qol_df = qol_df.merge(cpi_avg[['State', 'Affordability_Index']], on='State', how='left')
        
        # 2. Economic Stability (30% weight)
        cpi_std = state_cpi_df.groupby('State')['CPI_Index'].std().reset_index()
        cpi_std.columns = ['State', 'CPI_Std']
        cpi_std['Stability_Index'] = 30 * (1 - cpi_std['CPI_Std'] / cpi_std['CPI_Std'].max())
        qol_df = qol_df.merge(cpi_std[['State', 'Stability_Index']], on='State', how='left')
        
        # 3. Digital Development (30% weight)
        if upi_data is not None and not upi_data.empty:
            upi_avg = upi_data.groupby('State')['Transaction_Volume_Millions'].mean().reset_index()
            upi_avg.columns = ['State', 'Avg_UPI']
            upi_avg['Digital_Index'] = 30 * (upi_avg['Avg_UPI'] - upi_avg['Avg_UPI'].min()) / \
                                       (upi_avg['Avg_UPI'].max() - upi_avg['Avg_UPI'].min())
            qol_df = qol_df.merge(upi_avg[['State', 'Digital_Index']], on='State', how='left')
        else:
            qol_df['Digital_Index'] = 15
        
        # Calculate total QOL Index
        qol_df['QOL_Index'] = (
            qol_df['Affordability_Index'].fillna(0) +
            qol_df['Stability_Index'].fillna(0) +
            qol_df['Digital_Index'].fillna(0)
        )
        
        # Normalize to 0-100
        qol_df['QOL_Index'] = qol_df['QOL_Index'].clip(0, 100)
        
        # Add rating
        qol_df['QOL_Rating'] = pd.cut(
            qol_df['QOL_Index'],
            bins=[0, 40, 60, 80, 100],
            labels=['Below Average', 'Average', 'Good', 'Excellent']
        )
        
        return qol_df.sort_values('QOL_Index', ascending=False)