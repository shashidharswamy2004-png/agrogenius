import os
import base64
from dotenv import load_dotenv

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is not set. Please set your Gemini API key."
    )

# Gemini model
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.1,
    max_output_tokens=1024,
    google_api_key=GEMINI_API_KEY
)


# ============================================================
# IMAGE ANALYSIS
# ============================================================

def analyze_image_with_text(
    image_base64,
    user_query="What do you see in this image?",
    mime_type="image/jpeg"
):
    """Analyze an agricultural image using Gemini."""

    try:
        prompt = f"""
You are AgriGenius, an expert agricultural AI assistant.

You specialize in:

- Crop disease identification
- Plant health assessment
- Pest identification
- Soil condition analysis
- Crop growth stages
- Nutrient deficiency detection

When analyzing the image:

1. Identify the crop or plant if visible.
2. Look for disease symptoms.
3. Look for pest damage.
4. Assess overall plant health.
5. Suggest practical treatment.
6. Give prevention advice.

If the image is not related to agriculture, politely tell
the user that you can only analyze agricultural images.

User question:
{user_query}

Keep your answer under 200 words and give practical advice
that farmers can understand.
"""

        response = llm.invoke([
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_base64}"
                        }
                    }
                ]
            }
        ])

        return response.content

    except Exception as e:
        return f"Error analyzing image: {str(e)}"


# ============================================================
# CROP DISEASE ANALYSIS
# ============================================================

def analyze_crop_disease(
    image_base64,
    mime_type="image/jpeg"
):
    """Analyze crop image for diseases using Gemini."""

    try:
        prompt = """
You are the AgriGenius Crop Disease Detection System.

Analyze this crop or plant image.

Provide the following:

1. Plant Identified
2. Health Status
   - Healthy
   - Mild Issue
   - Moderate Issue
   - Severe Issue

3. Disease Detected
4. Symptoms Observed
5. Possible Causes
6. Treatment Recommendations
7. Prevention Tips

Consider:

- Fungal diseases
- Bacterial diseases
- Viral diseases
- Pest damage
- Nutrient deficiencies
- Environmental stress

If the image is not a plant or crop, respond:

"Please upload an image of a crop or plant for disease analysis."

Explain the results in simple language that farmers can understand.
"""

        response = llm.invoke([
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_base64}"
                        }
                    }
                ]
            }
        ])

        return response.content

    except Exception as e:
        return f"Error analyzing crop disease: {str(e)}"


# ============================================================
# WEATHER FARMING ADVICE
# ============================================================

def get_farming_advice(
    weather_data,
    crop_type="general"
):
    """Provide farming advice based on weather."""

    try:

        weather_summary = f"""
Location: {weather_data.get('name', 'Unknown')}
Temperature: {weather_data.get('main', {}).get('temp', 'N/A')}°C
Humidity: {weather_data.get('main', {}).get('humidity', 'N/A')}%
Weather: {weather_data.get('weather', [{}])[0].get('description', 'N/A')}
Wind Speed: {weather_data.get('wind', {}).get('speed', 'N/A')} m/s
"""

        prompt = f"""
You are AgriGenius Weather Advisory System.

Provide practical farming decisions based on the weather data.

Give advice about:

1. Today's Farming Activities
2. Activities to Avoid
3. Irrigation Advice
4. Pest and Disease Risks
5. Crop Protection
6. Best Time for Field Work

Weather:

{weather_summary}

Crop Type:

{crop_type}

Keep the advice practical and easy for farmers to understand.
"""

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:
        return f"Error getting farming advice: {str(e)}"


# ============================================================
# RESOURCE CALCULATOR
# ============================================================

def calculate_resources(
    crop_type,
    area,
    area_unit,
    soil_type,
    growth_stage
):
    """Calculate farming resource requirements."""

    try:

        prompt = f"""
You are AgriGenius Resource Calculator.

Calculate practical farming resource requirements.

Crop:
{crop_type}

Area:
{area} {area_unit}

Soil Type:
{soil_type}

Growth Stage:
{growth_stage}

Provide:

1. Water Requirements
   - Daily requirements
   - Weekly requirements

2. Fertilizer Requirements
   - NPK recommendations
   - Approximate quantity

3. Seed Requirements

4. Labor Estimate

5. Estimated Cost

6. Application Schedule

Use practical estimates and provide ranges where appropriate.

Explain the results clearly for farmers.
"""

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:
        return f"Error calculating resources: {str(e)}"


# ============================================================
# DOCUMENT FORMATTER
# ============================================================

def format_docs(docs):
    return "\n\n".join(
        doc.page_content for doc in docs
    )


# ============================================================
# AGRICULTURE RAG
# ============================================================

def setup_retrieval_qa(db):
    """Setup RAG chain for agricultural questions."""

    retriever = db.as_retriever(
        search_kwargs={"k": 4}
    )

    prompt_template = """
You are AgriGenius, an expert agricultural AI assistant.

Answer ONLY questions related to:

- Agriculture
- Farming
- Crops
- Livestock
- Soil
- Irrigation
- Fertilizers
- Plant diseases
- Pest management
- Sustainable farming

If the question is NOT related to agriculture, respond:

"I'm AgriGenius, specialized in agriculture. Please ask me
questions about farming, crops, soil, irrigation, or other
agricultural topics."

Use the provided context to answer accurately.

Explain answers in simple language that farmers can understand.

Keep answers under 150 words unless more detail is necessary.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:
"""

    prompt = PromptTemplate.from_template(
        prompt_template
    )

    chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain


# ============================================================
# SUSTAINABILITY RAG
# ============================================================

def setup_sustainability_qa(db):
    """Setup RAG chain for sustainable farming."""

    retriever = db.as_retriever(
        search_kwargs={"k": 4}
    )

    prompt_template = """
You are AgriGenius Sustainability Advisor.

Focus on environmentally sustainable farming.

Topics include:

- Organic farming
- Water conservation
- Soil health
- Reducing chemical usage
- Carbon footprint reduction
- Biodiversity
- Sustainable pest management
- Crop rotation
- Composting
- Natural fertilizers

Provide practical and eco-friendly advice that farmers
can implement.

CONTEXT:
{context}

QUESTION:
{question}

SUSTAINABLE FARMING ADVICE:
"""

    prompt = PromptTemplate.from_template(
        prompt_template
    )

    chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain