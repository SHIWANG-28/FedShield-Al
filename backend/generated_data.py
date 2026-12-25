import pandas as pd
import numpy as np

def create_hospital_data(records, filename):

    np.random.seed(42)

    age = np.random.randint(20, 90, records)
    bp = np.random.randint(90, 180, records)
    sugar = np.random.randint(70, 300, records)
    heartrate = np.random.randint(60, 130, records)

    risk = []

    for i in range(records):

        if (
            age[i] > 60
            and bp[i] > 140
            and sugar[i] > 180
        ):
            risk.append(1)

        else:
            risk.append(0)

    df = pd.DataFrame({
        "Age": age,
        "BP": bp,
        "Sugar": sugar,
        "HeartRate": heartrate,
        "Risk": risk
    })

    df.to_csv(filename, index=False)

    print(f"{filename} created")


create_hospital_data(1000, "hospital1.csv")
create_hospital_data(1000, "hospital2.csv")
create_hospital_data(1000, "hospital3.csv")