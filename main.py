import os
import json
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Force load variables from the .env file
# Tell Python to look inside the SEO_Project folder for the .env file
load_dotenv(os.path.join("env", ".env"))
app = Flask(__name__)

# Fetch the key from the environment and verify it exists
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from your .env file or system environment variables.")

# Initialize the Gemini client with the explicit key
client = genai.Client(api_key=api_key)

@app.route('/')
def index():
    return render_template('index.html')

# FIXED: Changed 'codecs' to 'methods' so Flask registers the POST route correctly
@app.route('/generate-seo', methods=['POST'])
def generate_seo():
    data = request.json
    
    product_id = data.get('productId', '').strip()
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    category = data.get('category', '').strip()
    brand = data.get('brand', '').strip()

    if not all([product_id, title, description, category, brand]):
        return jsonify({'error': 'All fields are required.'}), 400

    # Strict prompt to enforce your exact output specification
    prompt = f"""
    You are an expert e-commerce SEO specialist. Generate SEO assets based on the following product details:
    
    Product ID: {product_id}
    Product Title: {title}
    Product Description: {description}
    Category/Subcategory: {category}
    Brand: {brand}
    
    You must return a raw JSON object matching this exact schema:
    {{
      "seo_keywords": ["list", "of", "5-7", "relevant", "seo", "keywords"],
      "tags": ["4-6", "e-commerce", "tags"],
      "focus_keyphrase": "A single high-traffic focus keyphrase",
      "meta_title": "A compelling Meta Title under 60 characters that explicitly includes the focus keyphrase",
      "meta_description": "A keyword-rich Meta Description between 140 and 160 characters ending with a call to action.",
      "image_naming": "brand-product-category-key-feature.jpg"
    }}

    Rules for image_naming:
    - Must strictly follow the format: brand-product-category-key-feature.jpg
    - Everything must be lowercase.
    - Spaces must be replaced with hyphens.
    - Do not use special characters.
    
    Return ONLY valid JSON. No markdown code blocks, no trailing text.
    """

    try:
        # Using gemini-2.5-flash for fast, structured text generation
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        # Parse the JSON response from the AI
        seo_output = json.loads(response.text)
        
        # Append the requested Product ID back to the output payload
        seo_output['product_id'] = product_id
        
        return jsonify(seo_output)

    except Exception as e:
        return jsonify({'error': f'Failed to generate content: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True)