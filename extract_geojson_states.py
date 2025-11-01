"""
GeoJSON State Name Checker
Run this script to check which state names are in your GeoJSON file
and compare them with your data.
"""

import json
import pandas as pd

def check_geojson_states(geojson_path='data/raw/india_states.geojson'):
    """Extract and display all state names from GeoJSON file"""
    print("=" * 80)
    print("GEOJSON STATE NAME CHECKER")
    print("=" * 80)
    
    try:
        with open(geojson_path, 'r', encoding='utf-8') as f:
            geojson_data = json.load(f)
        
        print(f"\n✓ Successfully loaded GeoJSON from: {geojson_path}")
        
        # Check what properties are available
        if geojson_data.get('features'):
            first_feature = geojson_data['features'][0]
            print(f"\n📋 Available properties in GeoJSON:")
            for key in first_feature.get('properties', {}).keys():
                print(f"   - {key}")
            
            # Extract all state names
            state_names = set()
            for feature in geojson_data['features']:
                props = feature.get('properties', {})
                # Try common property names
                for key in ['ST_NM', 'NAME_1', 'name', 'State', 'STATE']:
                    if key in props:
                        state_names.add(props[key])
                        break
            
            print(f"\n🗺️  States found in GeoJSON ({len(state_names)}):")
            for state in sorted(state_names):
                print(f"   - {state}")
            
            return sorted(list(state_names))
        else:
            print("❌ No features found in GeoJSON")
            return []
            
    except FileNotFoundError:
        print(f"❌ File not found: {geojson_path}")
        print("   Please ensure the GeoJSON file exists at the specified path.")
        return []
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON: {e}")
        return []
    except Exception as e:
        print(f"❌ Error: {e}")
        return []


def check_data_states(cpi_path='data/raw/Statewise_CPI_2020_2025.csv',
                      upi_path='data/raw/Statewise_UPI_2024_2025.csv'):
    """Extract and display state names from your data files"""
    print("\n" + "=" * 80)
    print("DATA FILE STATE NAME CHECKER")
    print("=" * 80)
    
    all_states = set()
    
    # Check CPI data
    try:
        cpi_df = pd.read_csv(cpi_path)
        if 'State' in cpi_df.columns:
            cpi_states = cpi_df['State'].unique()
            all_states.update(cpi_states)
            print(f"\n✓ CPI Data - Found {len(cpi_states)} states")
            for state in sorted(cpi_states):
                print(f"   - {state}")
    except Exception as e:
        print(f"\n❌ Could not read CPI data: {e}")
    
    # Check UPI data
    try:
        upi_df = pd.read_csv(upi_path)
        if 'State' in upi_df.columns:
            upi_states = upi_df['State'].unique()
            all_states.update(upi_states)
            print(f"\n✓ UPI Data - Found {len(upi_states)} states")
            for state in sorted(upi_states):
                print(f"   - {state}")
    except Exception as e:
        print(f"\n❌ Could not read UPI data: {e}")
    
    return sorted(list(all_states))


def compare_states(geojson_states, data_states):
    """Compare state names between GeoJSON and data files"""
    print("\n" + "=" * 80)
    print("COMPARISON RESULTS")
    print("=" * 80)
    
    geojson_set = set(geojson_states)
    data_set = set(data_states)
    
    # Find matches
    matches = geojson_set & data_set
    print(f"\n✓ Exact Matches ({len(matches)}):")
    for state in sorted(matches):
        print(f"   ✓ {state}")
    
    # Find data states not in GeoJSON
    missing_in_geojson = data_set - geojson_set
    if missing_in_geojson:
        print(f"\n⚠️  States in data but NOT in GeoJSON ({len(missing_in_geojson)}):")
        for state in sorted(missing_in_geojson):
            print(f"   ✗ {state}")
            # Try to find close matches
            for geo_state in geojson_states:
                if state.lower() in geo_state.lower() or geo_state.lower() in state.lower():
                    print(f"      → Possible match: {geo_state}")
    
    # Find GeoJSON states not in data
    missing_in_data = geojson_set - data_set
    if missing_in_data:
        print(f"\n📍 States in GeoJSON but NOT in data ({len(missing_in_data)}):")
        for state in sorted(missing_in_data):
            print(f"   • {state}")
    
    # Generate mapping dictionary
    print("\n" + "=" * 80)
    print("SUGGESTED STATE MAPPING")
    print("=" * 80)
    print("\nAdd this to your DataProcessor class or Visualizer:\n")
    print("self.state_mapping = {")
    
    # Exact matches
    for state in sorted(matches):
        print(f"    '{state}': '{state}',")
    
    # Suggested mappings for close matches
    print("    # Suggested mappings (verify these):")
    for state in sorted(missing_in_geojson):
        possible_matches = [g for g in geojson_states 
                          if state.lower() in g.lower() or g.lower() in state.lower()]
        if possible_matches:
            print(f"    '{state}': '{possible_matches[0]}',  # Verify this mapping")
        else:
            print(f"    '{state}': 'UNKNOWN',  # Manual mapping needed")
    
    print("}")


if __name__ == "__main__":
    # Run the checks
    geojson_states = check_geojson_states()
    data_states = check_data_states()
    
    if geojson_states and data_states:
        compare_states(geojson_states, data_states)
    
    print("\n" + "=" * 80)
    print("NEXT STEPS:")
    print("=" * 80)
    print("""
1. Update the state_mapping dictionary in your Visualizer class
2. Ensure your DataProcessor normalizes state names consistently
3. Test the choropleth map visualization
4. If states still don't appear, check the featureidkey in plot_choropleth
   (it should match the property name from GeoJSON, e.g., 'properties.ST_NM')
    """)