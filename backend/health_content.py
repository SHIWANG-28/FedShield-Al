DISCLAIMER = (
    "This app provides educational health information only. It is not a "
    "medical diagnosis, treatment plan, or replacement for a qualified doctor."
)


DISEASE_GUIDE = {
    "heart-disease": {
        "title": "Heart Disease",
        "summary": (
            "Heart disease is a group of conditions that affect the heart and "
            "blood vessels. Risk can rise with high blood pressure, high "
            "cholesterol, diabetes, smoking, age, and family history."
        ),
        "common_symptoms": [
            "Chest pain, pressure, tightness, or discomfort",
            "Shortness of breath",
            "Pain or discomfort in the arm, shoulder, back, neck, jaw, or upper stomach",
            "Unusual fatigue, nausea, dizziness, or cold sweats",
        ],
        "risk_factors": [
            "High blood pressure",
            "High LDL cholesterol",
            "Diabetes or high blood sugar",
            "Smoking or tobacco use",
            "Low physical activity",
            "Unhealthy diet or obesity",
        ],
        "prevention_and_care": [
            "Check blood pressure, cholesterol, and blood sugar with a clinician.",
            "Avoid tobacco and secondhand smoke.",
            "Build regular physical activity into the week.",
            "Choose more vegetables, fruits, whole grains, lean protein, and less salt/sugar.",
            "Take prescribed medicines exactly as directed.",
        ],
        "urgent_signs": [
            "Call emergency services for chest pain/pressure, severe shortness of breath, fainting, or pain spreading to the arm/jaw/back.",
        ],
        "sources": [
            {
                "name": "CDC: About Heart Disease",
                "url": "https://www.cdc.gov/heart-disease/about/index.html",
            }
        ],
    },
    "stroke": {
        "title": "Stroke",
        "summary": (
            "A stroke happens when blood flow to the brain is blocked or a "
            "blood vessel in the brain bursts. Fast treatment can reduce the "
            "chance of disability or death."
        ),
        "common_symptoms": [
            "Sudden numbness or weakness in the face, arm, or leg, especially on one side",
            "Sudden confusion or trouble speaking",
            "Sudden trouble seeing in one or both eyes",
            "Sudden dizziness, loss of balance, or trouble walking",
            "Sudden severe headache with no known cause",
        ],
        "risk_factors": [
            "High blood pressure",
            "Smoking",
            "Diabetes",
            "High cholesterol",
            "Heart disease or atrial fibrillation",
        ],
        "prevention_and_care": [
            "Control blood pressure with a clinician's help.",
            "Do not smoke; ask for help quitting if needed.",
            "Manage diabetes, cholesterol, and heart rhythm problems.",
            "Stay physically active and follow a heart-healthy eating pattern.",
        ],
        "urgent_signs": [
            "Use F.A.S.T.: Face drooping, Arm weakness, Speech difficulty, Time to call emergency services.",
        ],
        "sources": [
            {
                "name": "CDC: Stroke Signs and Symptoms",
                "url": "https://www.cdc.gov/stroke/signs-symptoms/index.html",
            }
        ],
    },
    "type-2-diabetes": {
        "title": "Type 2 Diabetes",
        "summary": (
            "Type 2 diabetes is a chronic condition where the body has trouble "
            "using insulin well, which can keep blood sugar too high."
        ),
        "common_symptoms": [
            "Increased thirst",
            "Frequent urination",
            "Unexplained weight change",
            "Fatigue",
            "Blurred vision",
            "Slow-healing cuts or frequent infections",
        ],
        "risk_factors": [
            "Prediabetes",
            "Overweight or obesity",
            "Family history of diabetes",
            "Physical inactivity",
            "High blood pressure or abnormal cholesterol",
        ],
        "prevention_and_care": [
            "Ask a clinician about fasting glucose, A1C, or other appropriate testing.",
            "Use a balanced eating pattern with fewer sugary drinks and refined carbohydrates.",
            "Aim for regular activity and a sustainable weight plan if advised.",
            "Follow prescribed medicines and monitoring plans.",
        ],
        "urgent_signs": [
            "Seek urgent care for confusion, vomiting, severe dehydration, trouble breathing, or very high glucose with symptoms.",
        ],
        "sources": [
            {
                "name": "CDC: Diabetes Basics",
                "url": "https://www.cdc.gov/diabetes/about/index.html",
            }
        ],
    },
    "high-blood-pressure": {
        "title": "High Blood Pressure",
        "summary": (
            "High blood pressure means the force of blood against artery walls "
            "stays too high over time. It often has no warning signs, so "
            "measurement is important."
        ),
        "common_symptoms": [
            "Often no symptoms",
            "Some people may notice headaches, shortness of breath, or nosebleeds, but these are not reliable signs",
        ],
        "risk_factors": [
            "Older age",
            "Family history",
            "High-salt diet",
            "Low physical activity",
            "Tobacco use",
            "Diabetes, kidney disease, or obesity",
        ],
        "prevention_and_care": [
            "Measure blood pressure correctly and track readings.",
            "Reduce sodium and choose more potassium-rich whole foods if appropriate.",
            "Exercise regularly and limit alcohol.",
            "Take prescribed blood pressure medicine consistently.",
        ],
        "urgent_signs": [
            "Seek emergency help for very high readings with chest pain, shortness of breath, weakness, vision changes, confusion, or severe headache.",
        ],
        "sources": [
            {
                "name": "CDC: About High Blood Pressure",
                "url": "https://www.cdc.gov/high-blood-pressure/about/index.html",
            }
        ],
    },
}


KEYWORDS = {
    "heart-disease": ["heart", "chest", "cardiac", "attack", "cholesterol"],
    "stroke": ["stroke", "fast", "face", "speech", "weakness", "paralysis"],
    "type-2-diabetes": ["diabetes", "sugar", "glucose", "a1c", "insulin"],
    "high-blood-pressure": ["blood pressure", "bp", "hypertension"],
}


def list_diseases():
    return [
        {"slug": slug, "title": content["title"], "summary": content["summary"]}
        for slug, content in DISEASE_GUIDE.items()
    ]


def get_disease(slug):
    disease = DISEASE_GUIDE.get(slug)
    if not disease:
        return None

    return {"slug": slug, **disease, "disclaimer": DISCLAIMER}


def answer_health_question(question):
    cleaned = (question or "").strip().lower()
    matched_slug = None

    for slug, words in KEYWORDS.items():
        if any(word in cleaned for word in words):
            matched_slug = slug
            break

    if matched_slug is None:
        return {
            "answer": (
                "I can help with heart disease, stroke, type 2 diabetes, and "
                "high blood pressure right now. Ask about symptoms, risk "
                "factors, prevention, or when to seek urgent care."
            ),
            "disclaimer": DISCLAIMER,
            "sources": [],
        }

    disease = get_disease(matched_slug)
    return {
        "topic": disease["title"],
        "answer": disease["summary"],
        "common_symptoms": disease["common_symptoms"],
        "prevention_and_care": disease["prevention_and_care"],
        "urgent_signs": disease["urgent_signs"],
        "sources": disease["sources"],
        "disclaimer": DISCLAIMER,
    }
