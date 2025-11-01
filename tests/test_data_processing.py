import pandas as pd
import numpy as np
import pytest
from src.data_processing import DataProcessor

@pytest.fixture
def sample_cpi_data():
    data = {
        'Year': [2022, 2022, 2022, 2023, 2023, 2023],
        'Month': ['January', 'February', 'March', 'January', 'February', 'March'],
        'Combined_CPI': [100, 101, 102, 105, 106, 107],
        'State': ['Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra']
    }
    return pd.DataFrame(data)

@pytest.fixture
def sample_state_cpi_data():
    data = {
        'Year': [2022, 2022, 2022, 2023, 2023, 2023, 2022, 2022, 2022, 2023, 2023, 2023],
        'Month': ['January', 'February', 'March', 'January', 'February', 'March', 'January', 'February', 'March', 'January', 'February', 'March'],
        'CPI_Index': [100, 101, 102, 105, 106, 107, 90, 91, 92, 95, 96, 97],
        'State': ['Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra', 'Karnataka', 'Karnataka', 'Karnataka', 'Karnataka', 'Karnataka', 'Karnataka']
    }
    return pd.DataFrame(data)

@pytest.fixture
def data_processor():
    # Create dummy CSV files for testing
    cpi_data = pd.DataFrame({
        'Year': [2022, 2022, 2022, 2023, 2023, 2023],
        'Month': ['January', 'February', 'March', 'January', 'February', 'March'],
        'Combined_CPI': [100, 101, 102, 105, 106, 107]
    })
    cpi_data.to_csv('test_cpi.csv', index=False)

    state_cpi_data = pd.DataFrame({
        'Year': [2022, 2022, 2022, 2023, 2023, 2023],
        'Month': ['January', 'February', 'March', 'January', 'February', 'March'],
        'Combined_CPI': [100, 101, 102, 105, 106, 107],
        'State': ['Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra', 'Maharashtra']
    })
    state_cpi_data.to_csv('test_state_cpi.csv', index=False)

    processor = DataProcessor(
        cpi_path='test_cpi.csv',
        state_cpi_path='test_state_cpi.csv'
    )
    yield processor
    # Clean up dummy CSV files
    import os
    os.remove('test_cpi.csv')
    os.remove('test_state_cpi.csv')

class TestDataProcessor:
    def test_calculate_inflation_rate(self, data_processor, sample_state_cpi_data):
        df = sample_state_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        # To calculate inflation rate, we need at least 12 months of data for pct_change(12)
        # Let's create a more suitable sample data for inflation rate testing
        inflation_data = {
            'Year': [2021]*12 + [2022]*12 + [2023]*3,
            'Month': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'] * 2 + ['January', 'February', 'March'],
            'CPI_Index': [100, 100.5, 101, 101.5, 102, 102.5, 103, 103.5, 104, 104.5, 105, 105.5, 
                          106, 106.5, 107, 107.5, 108, 108.5, 109, 109.5, 110, 110.5, 111, 111.5,
                          112, 112.5, 113],
            'State': ['Maharashtra'] * 27
        }
        df_inflation = pd.DataFrame(inflation_data)
        df_inflation['Date'] = pd.to_datetime(df_inflation['Year'].astype(str) + '-' + df_inflation['Month'], format='%Y-%B')
        df_inflation = df_inflation.sort_values('Date')

        result_df = data_processor.calculate_inflation_rate(df_inflation, 'CPI_Index', fill_value=0)
        
        # Expected inflation rate for Jan 2022: ((106 - 100) / 100) * 100 = 6.0
        # Expected inflation rate for Feb 2022: ((106.5 - 100.5) / 100.5) * 100 = 5.97
        # ... and so on
        assert 'Inflation_Rate' in result_df.columns
        assert result_df['Inflation_Rate'].iloc[12] == pytest.approx(6.0)
        assert result_df['Inflation_Rate'].iloc[13] == pytest.approx(5.970149253731343)
        assert result_df['Inflation_Rate'].iloc[0] == 0 # fill_value

    def test_calculate_growth_rate(self, data_processor, sample_state_cpi_data):
        df = sample_state_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        result_df = data_processor.calculate_growth_rate(df, 'CPI_Index', fill_value=0)
        assert 'Growth_Rate' in result_df.columns
        assert result_df['Growth_Rate'].iloc[0] == 0.0 # fill_value for Maharashtra (Jan 2022)
        assert result_df['Growth_Rate'].iloc[1] == 0.0 # fill_value for Karnataka (Jan 2022)
        assert result_df['Growth_Rate'].iloc[2] == pytest.approx(1.0) # ((101-100)/100)*100 for Maharashtra (Feb 2022)
        assert result_df['Growth_Rate'].iloc[3] == pytest.approx(1.1111111111111112) # ((91-90)/90)*100 for Karnataka (Feb 2022)

    def test_calculate_rate_of_change(self, data_processor, sample_state_cpi_data):
        df = sample_state_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        result_df = data_processor.calculate_rate_of_change(df, 'CPI_Index', period=1)
        assert 'CPI_Index_Rate_of_Change_1' in result_df.columns
        assert result_df['CPI_Index_Rate_of_Change_1'].iloc[0] == pytest.approx(0.0) # First value for Maharashtra (Jan 2022)
        assert result_df['CPI_Index_Rate_of_Change_1'].iloc[1] == pytest.approx(0.0) # First value for Karnataka (Jan 2022)
        assert result_df['CPI_Index_Rate_of_Change_1'].iloc[2] == pytest.approx(1.0) # ((101-100)/100)*100 for Maharashtra (Feb 2022)
        assert result_df['CPI_Index_Rate_of_Change_1'].iloc[3] == pytest.approx(1.1111111111111112) # ((91-90)/90)*100 for Karnataka (Feb 2022)

    def test_validate_states(self, data_processor):
        df = pd.DataFrame({
            'State': ['Maharashtra', 'Karnataka', 'Invalid State', 'Delhi'],
            'Value': [1, 2, 3, 4]
        })
        supported_df, unsupported_states = data_processor.validate_states(df, 'State')
        assert len(supported_df) == 3
        assert 'Invalid State' in unsupported_states
        assert 'Maharashtra' in supported_df['State'].tolist()

    def test_calculate_yearly_stats(self, data_processor, sample_state_cpi_data):
        df = sample_state_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        yearly_stats = data_processor.calculate_yearly_stats(df, 'CPI_Index')
        assert 'mean' in yearly_stats.columns.levels[1]
        # For Maharashtra in 2022: (100 + 101 + 102) / 3 = 101
        assert yearly_stats[(yearly_stats['Year'] == 2022) & (yearly_stats['State'] == 'Maharashtra')][('CPI_Index', 'mean')].iloc[0] == pytest.approx(101.0)

    def test_get_state_comparison(self, data_processor, sample_state_cpi_data):
        df = sample_state_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        comparison = data_processor.get_state_comparison(df, 2023, 'CPI_Index')
        assert comparison.index.tolist() == ['Maharashtra', 'Karnataka']
        assert comparison.loc['Maharashtra'] == pytest.approx(106)

    def test_calculate_yoy_growth(self, data_processor, sample_state_cpi_data):
        df = sample_state_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        # Need more data for YoY growth, similar to inflation rate test
        yoy_data = {
            'Year': [2021]*12 + [2022]*12 + [2023]*3,
            'Month': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'] * 2 + ['January', 'February', 'March'],
            'CPI_Index': [100, 100.5, 101, 101.5, 102, 102.5, 103, 103.5, 104, 104.5, 105, 105.5, 
                          106, 106.5, 107, 107.5, 108, 108.5, 109, 109.5, 110, 110.5, 111, 111.5,
                          112, 112.5, 113],
            'State': ['Maharashtra'] * 27
        }
        df_yoy = pd.DataFrame(yoy_data)
        df_yoy['Date'] = pd.to_datetime(df_yoy['Year'].astype(str) + '-' + df_yoy['Month'], format='%Y-%B')
        df_yoy = df_yoy.sort_values('Date')

        result_df = data_processor.calculate_yoy_growth(df_yoy, 'CPI_Index')
        assert 'CPI_Index_YoY' in result_df.columns
        assert result_df['CPI_Index_YoY'].iloc[12] == pytest.approx(6.0)

    def test_calculate_rate_of_change(self, data_processor, sample_state_cpi_data):
        df = sample_state_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        result_df = data_processor.calculate_rate_of_change(df, 'CPI_Index', period=1)
        assert 'CPI_Index_Rate_of_Change_1' in result_df.columns
        assert result_df['CPI_Index_Rate_of_Change_1'].iloc[0] == pytest.approx(0.0) # First value for each group is 0.0 after fillna(0)
        assert result_df['CPI_Index_Rate_of_Change_1'].iloc[1] == pytest.approx(0.0) # First value for the second group is 0.0 after fillna(0)

    def test_calculate_rate_of_change_from_base(self, data_processor, sample_cpi_data):
        df = sample_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        result_df = data_processor.calculate_rate_of_change_from_base(df, 'Combined_CPI', base_value=100)
        assert 'Combined_CPI_Rate_of_Change' in result_df.columns
        assert result_df['Combined_CPI_Rate_of_Change'].iloc[0] == pytest.approx(0.0)
        assert result_df['Combined_CPI_Rate_of_Change'].iloc[1] == pytest.approx(1.0)

    def test_calculate_cost_of_living(self, data_processor, sample_state_cpi_data):
        df = sample_state_cpi_data.copy()
        df['Date'] = pd.to_datetime(df['Year'].astype(str) + '-' + df['Month'], format='%Y-%B')
        df = df.sort_values('Date')

        # Add CPI_Index column for testing cost of living
        df['CPI_Index'] = [110, 115, 125, 185, 190, 110, 100, 105, 115, 170, 175, 100]

        result_df = data_processor.calculate_cost_of_living(df)
        assert 'Cost_of_Living_Category' in result_df.columns
        assert result_df['Cost_of_Living_Category'].iloc[0] == 'Low'
        assert result_df['Cost_of_Living_Category'].iloc[2] == 'Medium'
        assert result_df['Cost_of_Living_Category'].iloc[3] == 'High'