import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.inference.predictor import predictor

# Case 1: Should stay natural_disaster (has keyword)
print("Case 1:", predictor.predict("A magnitude 7.2 earthquake struck the region, disrupting factory operations for weeks."))

# Case 2: Should get downgraded to other (no disaster keyword)
print("Case 2:", predictor.predict("The company announced quarterly earnings results with modest growth in Q3."))

# Case 3: Confirm transport_delay still works
print("Case 3:", predictor.predict("Trucking delays at the border crossing added three days to delivery times."))