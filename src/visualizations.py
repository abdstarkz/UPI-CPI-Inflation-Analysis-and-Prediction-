import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

class Visualizer:
    def __init__(self):
        self.color_palette = px.colors.qualitative.Set3
        self.template = 'plotly_white'
        self.font_size = 12
        self.title_font_size = 16
        
        # Updated State name mapping for GeoJSON compatibility
        # Maps data state names to GeoJSON ST_NM property names
        # Updated for common mismatches like Odisha/Orissa, Puducherry/Pondicherry
        self.state_mapping = {
            'Andhra Pradesh': 'Andhra Pradesh',
            'Arunachal Pradesh': 'Arunachal Pradesh',
            'Assam': 'Assam',
            'Bihar': 'Bihar',
            'Chhattisgarh': 'Chhattisgarh',
            'Goa': 'Goa',
            'Gujarat': 'Gujarat',
            'Haryana': 'Haryana',
            'Himachal Pradesh': 'Himachal Pradesh',
            'Jharkhand': 'Jharkhand',
            'Karnataka': 'Karnataka',
            'Kerala': 'Kerala',
            'Madhya Pradesh': 'Madhya Pradesh',
            'Maharashtra': 'Maharashtra',
            'Manipur': 'Manipur',
            'Meghalaya': 'Meghalaya',
            'Mizoram': 'Mizoram',
            'Nagaland': 'Nagaland',
            'Odisha': 'Orissa',  # GeoJSON uses 'Orissa'
            'Punjab': 'Punjab',
            'Rajasthan': 'Rajasthan',
            'Sikkim': 'Sikkim',
            'Tamil Nadu': 'Tamil Nadu',
            'Telangana': 'Telangana',  # Assuming updated GeoJSON includes it
            'Tripura': 'Tripura',
            'Uttar Pradesh': 'Uttar Pradesh',
            'Uttarakhand': 'Uttarakhand',
            'West Bengal': 'West Bengal',
            'Andaman & Nicobar': 'Andaman & Nicobar Island',
            'Andaman and Nicobar Islands': 'Andaman & Nicobar Island',
            'Andaman and Nicobar': 'Andaman & Nicobar Island',
            'Chandigarh': 'Chandigarh',
            'Dadra and Nagar Haveli': 'Dadara & Nagar Havelli',
            'Dadra and Nagar Haveli and Daman and Diu': 'Dadara & Nagar Havelli',
            'Daman and Diu': 'Daman & Diu',
            'Delhi': 'NCT of Delhi',
            'Jammu and Kashmir': 'Jammu & Kashmir',
            'Lakshadweep': 'Lakshadweep',
            'Puducherry': 'Pondicherry',  # GeoJSON uses 'Pondicherry'
            'Ladakh': 'Ladakh',  # If GeoJSON lacks it, consider mapping to 'Jammu & Kashmir' or excluding
            'Orissa': 'Orissa'  # Legacy name
        }

    def _update_layout(self, fig, title):
        fig.update_layout(
            title_text=title,
            title_font_size=self.title_font_size,
            font=dict(
                size=self.font_size,
                color="#333"
            ),
            hoverlabel=dict(
                bgcolor="white",
                font_size=self.font_size,
                font_family="sans-serif"
            ),
            template=self.template,
            height=500
        )
        return fig
    
    def plot_time_series(self, df, x, y, color=None, title="Time Series", y_axis_title=None):
        """Create interactive time series plot"""
        if df.empty:
            return go.Figure().update_layout(title=title)
        if y_axis_title is None:
            y_axis_title = y.replace('_', ' ').title()
        fig = px.line(df, x=x, y=y, color=color, 
                     title=title,
                     labels={y: y_axis_title})
        fig.update_layout(
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
        return self._update_layout(fig, title)
    
    def plot_bar_chart(self, df, x, y, title="Bar Chart", y_axis_title=None):
        """Create bar chart"""
        if df.empty:
            return go.Figure().update_layout(title=title)
        if y_axis_title is None:
            y_axis_title = y.replace('_', ' ').title()
        fig = px.bar(df, x=x, y=y, 
                    title=title,
                    color=y,
                    color_continuous_scale='Blues',
                    labels={y: y_axis_title})
        fig.update_layout(
            template='plotly_white',
            height=500,
            showlegend=False
        )
        return self._update_layout(fig, title)
    
    def plot_heatmap(self, df, x, y, z, title="Heatmap", color_bar_title=None, zmin=None, zmax=None, zmid=None):
        """Create heatmap"""
        if df.empty:
            return go.Figure().update_layout(title=title)
        pivot_df = df.pivot_table(values=z, index=y, columns=x)
        
        fig = go.Figure(data=go.Heatmap(
            z=pivot_df.values,
            x=pivot_df.columns,
            y=pivot_df.index,
            colorscale='RdYlGn_r',
            zmin=zmin,
            zmax=zmax,
            zmid=zmid,
            text=pivot_df.values,
            texttemplate='%{text:.2f}',
            textfont={"size": 10},
            colorbar_title=color_bar_title if color_bar_title else z.replace('_', ' ').title()
        ))
        
        fig.update_layout(
            template='plotly_white',
            height=600
        )
        return self._update_layout(fig, title)
    
    def plot_choropleth(self, df, locations, z, title="State-wise Map", 
                       color_bar_title=None, color_continuous_scale='Reds'):
        """Create India map (choropleth) with proper state mapping"""
        if df.empty:
            return go.Figure().update_layout(title=title)
        
        # Exclude 'All India' if present, as it's not a geographic state
        df = df[df[locations] != 'All India'].copy() if 'All India' in df[locations].values else df.copy()
        
        # Create a copy and map state names to GeoJSON names
        df_mapped = df.copy()
        df_mapped['Mapped_State'] = df_mapped[locations].map(self.state_mapping)
        
        # Remove unmapped states and warn
        unmapped = df_mapped[df_mapped['Mapped_State'].isna()][locations].unique()
        if len(unmapped) > 0:
            print(f"Warning: Could not map states: {', '.join(map(str, unmapped))}")
        
        df_mapped = df_mapped.dropna(subset=['Mapped_State'])
        
        if df_mapped.empty:
            return go.Figure().update_layout(
                title=title,
                annotations=[dict(
                    text="No mappable states found in data",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False
                )]
            )
        
        try:
            fig = px.choropleth(
                df_mapped,
                geojson="https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson",
                featureidkey='properties.ST_NM',
                locations='Mapped_State',
                color=z,
                color_continuous_scale=color_continuous_scale,
                title=title,
                hover_name=locations,
                hover_data={z: ':.2f', 'Mapped_State': False},
                labels={z: color_bar_title if color_bar_title else z.replace('_', ' ').title()}
            )
            
            fig.update_geos(
                fitbounds="locations", 
                visible=False
            )
            fig.update_layout(height=600)
            return self._update_layout(fig, title)
        except Exception as e:
            print(f"Choropleth error: {e}")
            return go.Figure().update_layout(
                title=title,
                annotations=[dict(
                    text=f"Error creating map: {str(e)}",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5, showarrow=False
                )]
            )
    
    def plot_comparison(self, df, categories, values, title="Comparison", y_axis_title=None):
        """Create comparison chart"""
        if df.empty:
            return go.Figure().update_layout(title=title)
        if y_axis_title is None:
            y_axis_title = values.replace('_', ' ').title()
        fig = go.Figure(data=[
            go.Bar(name='Value', x=categories, y=values, 
                  marker_color='indianred',
                  labels={values: y_axis_title})
        ])
        
        fig.update_layout(
            template='plotly_white',
            height=400
        )
        return self._update_layout(fig, title)
    
    def plot_multi_line(self, df, x, y_columns, title="Multi-Line Chart"):
        """Create multi-line chart"""
        if df.empty:
            return go.Figure().update_layout(title=title)
        fig = go.Figure()
        
        for col in y_columns:
            fig.add_trace(go.Scatter(
                x=df[x], 
                y=df[col],
                mode='lines+markers',
                name=col.replace('_', ' ').title()
            ))
        
        fig.update_layout(
            template='plotly_white',
            height=500,
            hovermode='x unified'
        )
        return self._update_layout(fig, title)
    
    def plot_inflation_heatmap(self, df, title="Inflation Rate Heatmap", color_bar_title=None, zmin=None, zmax=None, zmid=None):
        """Create a heatmap for inflation rates"""
        if df.empty:
            return go.Figure().update_layout(title=title)
        
        # Ensure 'Year' and 'Month' are in the correct format for pivoting
        df = df.copy()
        
        # Create a pivot table for the heatmap
        pivot_df = df.pivot_table(values='Inflation_Rate', index='State', columns='Year')
        
        fig = go.Figure(data=go.Heatmap(
            z=pivot_df.values,
            x=pivot_df.columns,
            y=pivot_df.index,
            colorscale='RdYlGn_r',
            zmin=zmin,
            zmax=zmax,
            zmid=zmid,
            text=pivot_df.values,
            texttemplate='%{text:.2f}%',
            textfont={"size": 10},
            colorbar_title=color_bar_title if color_bar_title else "Inflation Rate (%)"
        ))
        
        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="State",
            template='plotly_white',
            height=600
        )
        return self._update_layout(fig, title)
    
    def plot_historical_vs_prediction(self, historical_df, prediction_df, date_col, value_col, 
                                     title="Historical vs. Prediction", y_axis_title=None):
        """
        Generates a comparative chart showing historical trends and predictions.
        
        Args:
            historical_df (pd.DataFrame): DataFrame containing historical data.
            prediction_df (pd.DataFrame): DataFrame containing prediction data.
            date_col (str): Name of the date column.
            value_col (str): Name of the value column to plot.
            title (str): Title of the chart.
            y_axis_title (str): Y-axis label.
            
        Returns:
            plotly.graph_objects.Figure: A Plotly line chart figure.
        """
        if historical_df.empty and prediction_df.empty:
            return go.Figure().update_layout(title=title)
        
        if y_axis_title is None:
            y_axis_title = value_col.replace('_', ' ').title()
        
        fig = go.Figure()
        
        # Add historical data
        if not historical_df.empty:
            fig.add_trace(go.Scatter(
                x=historical_df[date_col],
                y=historical_df[value_col],
                mode='lines',
                name='Historical',
                line=dict(color='blue', width=2)
            ))
        
        # Add prediction data
        if not prediction_df.empty:
            fig.add_trace(go.Scatter(
                x=prediction_df[date_col],
                y=prediction_df[value_col],
                mode='lines',
                name='Prediction',
                line=dict(color='red', dash='dash', width=2)
            ))
        
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title=y_axis_title,
            template='plotly_white',
            hovermode='x unified',
            height=500,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        return self._update_layout(fig, title)