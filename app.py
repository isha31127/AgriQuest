import streamlit as st
import json

# Page config for better layout
st.set_page_config(page_title="Kerala Farmers Recommendation System", layout="wide")

# Load knowledge base
@st.cache_data  # Cache for performance (reloads only if JSON changes)
def load_knowledge_base(file_path='crop_knowledge.json'):
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        st.error("crop_knowledge.json not found! Please add it to the app folder.")
        st.stop()
    except json.JSONDecodeError:
        st.error("Invalid JSON in crop_knowledge.json! Please check the file.")
        st.stop()

# Helper functions (same as original)
def get_location_zone(location):
    coastal = ['Thiruvananthapuram', 'Kollam', 'Alappuzha', 'Ernakulam', 'Thrissur', 'Kasaragod']
    highland = ['Wayanad', 'Palakkad', 'Idukki', 'Pathanamthitta', 'Kottayam']
    if any(d in location for d in coastal):
        return 'Coastal'
    elif any(d in location for d in highland):
        return 'Highland'
    return 'Inland'

def get_farm_size_category(size):
    if size < 2:
        return 'Small'
    elif size < 20:
        return 'Medium'
    else:
        return 'Large'

# Recommendation engine (adapted for Markdown output, with fix for general_tips key)
def generate_recommendations(inputs, knowledge):
    crop = inputs['crop'].title()
    if crop not in knowledge['crops']:
        return f"## Error\nUnsupported crop: {crop}. Supported: Rice, Coconut, Pepper, Banana, Rubber."
    
    crop_data = knowledge['crops'][crop]
    location_zone = get_location_zone(inputs['location'])
    farm_size_cat = get_farm_size_category(inputs['farm_size'])
    
    # What to Do (step-by-step)
    steps = f"""
    ### What to Do for {crop} in {inputs['location']} ({location_zone})
    1. **Soil Preparation**: Test soil (pH {crop_data['soil_type']}). Amend with lime if acidic.
    2. **Planting**: Time: {crop_data['planting_season']}. Use {crop_data['location_specific'].get(location_zone, 'local variety')}.
    3. **Care**: Water: {crop_data['water_needs']}. Fertilize: {crop_data['fertilizer']}. Monitor for {crop_data['pests_diseases']}.
    4. **Harvest**: Expect {crop_data['yield_estimate']} yield. Harvest when mature.
    """
    
    # Resource Optimization (FIXED: Append '_farm' to key)
    general_tips_key = farm_size_cat.lower() + '_farm'
    general_tip = knowledge['general_tips'].get(general_tips_key, f"General tips for {farm_size_cat} farms not available—focus on sustainable practices.")
    beginner_tip = knowledge['general_tips'].get('beginner', "Start with demo plots; attend Krishi Vigyan Kendra trainings.") if inputs['experience'] == 'beginner' else 'Consult experts.'
    opt = f"""
    ### Resource Optimization ({farm_size_cat} farm, {inputs['soil_type']} soil, {inputs['water_availability']} water)
    - **Water**: Use drip if {inputs['water_availability']} is limited—saves 20-30%. Mulch with crop residue.
    - **Fertilizers**: Apply {crop_data['fertilizer']}; integrate organics to reduce costs by 40%. For {inputs['budget']}, seek subsidies.
    - **Pests**: IPM—biological controls over chemicals. Rotate crops to prevent soil depletion.
    - **General ({farm_size_cat})**: {general_tip}. For {inputs['experience']}: {beginner_tip}
    {crop_data['optimization']}
    """
    
    # Crop Knowledge
    knowledge_section = f"""
    ### Detailed Knowledge on {crop}
    {crop_data['description']}
    - **Soil**: {crop_data['soil_type']}
    - **Nutrition**: Balanced NPK; add micronutrients if {inputs['soil_type']} is deficient.
    - **Challenges**: In Kerala monsoons, ensure drainage. Market price: ~₹20-50/kg (check e-NAM).
    - **Sustainability**: Use eco-friendly practices for GI tags (e.g., Wayanad spices).
    """
    
    return steps + "\n\n" + opt + "\n\n" + knowledge_section

# Main Streamlit App
def main():
    st.title("🌿 Kerala Farmers Recommendation System")
    st.markdown("Enter your farming details below to get personalized recommendations on crop management, resource optimization, and detailed knowledge.")

    # Load knowledge base once
    knowledge = load_knowledge_base()

    # Sidebar for inputs (or main column; sidebar for compactness)
    st.sidebar.header("Enter Your Details")
    
    location = st.sidebar.text_input("Location (District, e.g., Wayanad)", placeholder="Wayanad")
    farm_size = st.sidebar.number_input("Farm Size (acres)", min_value=0.1, value=1.5, step=0.1)
    crop = st.sidebar.text_input("Crop Name (e.g., Pepper)", placeholder="Pepper")
    
    soil_type = st.sidebar.text_input("Soil Type (e.g., laterite)", placeholder="laterite")
    water_availability = st.sidebar.selectbox("Water Availability", ["irrigated", "rain-fed"], index=1)
    experience = st.sidebar.selectbox("Experience Level", ["beginner", "expert"], index=0)
    budget = st.sidebar.selectbox("Budget", ["low", "medium", "high"], index=0)
    
    # Submit button
    if st.sidebar.button("Get Recommendations", type="primary"):
        if not all([location, crop, farm_size > 0]):
            st.sidebar.error("Please fill required fields: Location, Crop, Farm Size.")
        else:
            with st.spinner("Generating recommendations..."):
                inputs = {
                    'location': location,
                    'farm_size': farm_size,
                    'crop': crop,
                    'soil_type': soil_type or 'unknown',
                    'water_availability': water_availability,
                    'experience': experience,
                    'budget': budget
                }
                recommendations = generate_recommendations(inputs, knowledge)
                st.success("Recommendations generated!")
                st.markdown(recommendations)
    
    # Footer info
    st.sidebar.markdown("---")
    st.sidebar.markdown("Powered by Kerala Agricultural University data. For more, visit [KAU](https://kau.in).")

if __name__ == "__main__":
    main()
