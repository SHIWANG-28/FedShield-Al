import os


def ask_gemini(question):
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        return (
            "Gemini is not configured. Add GEMINI_API_KEY to the environment, "
            "or use the built-in source-backed health guide."
        )

    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.0-flash")
        prompt = (
            "You are a cautious health education assistant. Do not diagnose. "
            "Encourage emergency care for severe or urgent symptoms and remind "
            "the user to consult a qualified clinician.\n\n"
            f"Question: {question}"
        )
        response = model.generate_content(prompt)
        return response.text
    except Exception as exc:
        return f"Gemini Error: {str(exc)}"
