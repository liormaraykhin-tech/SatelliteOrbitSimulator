import streamlit as st
import numpy as np
from physics import G ,EARTH_MASS
from physics import EARTH_RADIUS
from main import calculate_orbit

st.title("Satellite Orbit Simulator")

# Allow the user to select an orbital configuration from the sidebar
orbit_choice=st.sidebar.selectbox(
    "Orbit Type",
    ["Custom", "Circular", "Elliptical", "High"]
)

# Allow the user to adjust the satellite's initial altitude, speed, and orbital inclination
# Units: altitude in kilometers, speed in km/s, and inclination in degrees
altitude_km = st.sidebar.slider(label="Initial Altitude [km]", min_value=200, max_value=2000, value=629,step=1)
if(orbit_choice=="Custom"):
    speed_kms= st.sidebar.slider(label="Initial Speed [km/s]", min_value=5.0, max_value=10.0, value=7.5,step=0.1)
inclination_deg=st.sidebar.slider(label="Orbital Inclination [deg]", min_value=0, max_value=180, value=0,step=1)

# Calculate the satellite's initial position relative to Earth's center in meters
# Convert the orbital inclination from degrees to radians
position=np.array([EARTH_RADIUS+altitude_km*1000,0,0])
inclination_rad=np.radians(inclination_deg)

# Calculate the required speed for a circular orbit
# Formula: v_circular = sqrt(G * M / r)
# G = gravitational constant, M = Earth's mass, r = orbital radius
circular_speed = np.sqrt(G * EARTH_MASS / np.linalg.norm(position))

# Set the initial orbital speed based on the selected orbit configuration
# Circular: calculated speed, Elliptical: 97% of circular speed, High: 7.9 km/s
if orbit_choice=="Circular":
    speed_kms=circular_speed/1000
elif orbit_choice=="Elliptical":
    speed_kms=0.97*circular_speed/1000
elif orbit_choice=="High":
    speed_kms=7.9
st.sidebar.metric("Orbital Speed", f"{speed_kms:.2f} km/s")

# Calculate the initial velocity vector in m/s using the orbital inclination
# Convert speed from km/s to m/s and split it into Y and Z components
velocity=np.array([0,speed_kms*1000*np.cos(inclination_rad),speed_kms * 1000 * np.sin(inclination_rad)])
escape_speed=np.sqrt(2*G * EARTH_MASS / np.linalg.norm(position))

# Check whether the satellite reaches escape velocity
# Display a warning if the satellite cannot remain in a closed orbit
if(speed_kms*1000>=escape_speed):
    st.warning("Escape trajectory: the satellite will not remain in a closed orbit")

else:
    # Classify the orbit based on its initial speed
    # Treat speeds within 50 m/s of circular speed as circular orbits
    if abs(circular_speed - speed_kms * 1000) < 50:
        orbit_type = "circular"

    else:
        if orbit_choice == "High":
            orbit_type = "high"
        else:
            orbit_type = "elliptical"

    # Run the orbital simulation and generate the 3D orbit and energy error plots
    # Retrieve the orbital period in seconds
    fig, energy_fig, orbit_period, perigee_altitude = calculate_orbit(position, velocity, orbit_type)

    # Display a critical warning when the satellite's orbit intersects Earth
    if perigee_altitude < 0:
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #450A0A, #7F1D1D);
            border: 2px solid #FF3333;
            border-radius: 12px;
            padding: 24px;
            text-align: center;
            box-shadow: 0 0 24px rgba(255, 0, 0, 0.35);
        ">
            <h1 style="color: #FF4545; margin: 0;">
                🚨 CRITICAL ALERT 🚨
            </h1>
            <h2 style="color: white;">
                EARTH IMPACT TRAJECTORY
            </h2>
            <p style="color: #FECACA; font-size: 18px;">
                WARNING: SATELLITE COLLISION PREDICTED
            </p>
            <p style="color: white; font-size: 16px;">
                Perigee Altitude: {perigee_altitude:.2f} km
            </p>
            <p style="color: #FCA5A5; font-weight: bold;">
                MISSION STATUS: CRITICAL
            </p>
        </div>
        """, unsafe_allow_html=True)
    # Remove the Plotly title to prevent text clipping in Streamlit
    fig.update_layout(title_text="")

    # Display the orbit type and orbital period in minutes above the plots
    st.subheader(f"Satellite Orbit Simulator — {orbit_type.upper()} | Orbital Period: {orbit_period / 60:.2f} min")
    st.plotly_chart(fig)
    st.plotly_chart(energy_fig)





