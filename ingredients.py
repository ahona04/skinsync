# ingredients.py
from flask import Blueprint, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI
import os

# Load environment variables
load_dotenv()

# Create a blueprint for ingredients routes
ingredients_bp = Blueprint('ingredients', __name__)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

@ingredients_bp.route('/api/decode-ingredient', methods=['POST'])
def decode_ingredient():
    try:
        data = request.json
        ingredient = data.get('ingredient', '').strip()
        
        if not ingredient:
            return jsonify({"error": "No ingredient provided"}), 400
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a cosmetic chemistry expert. Provide brief, accurate information about cosmetic ingredients. Format your response as: DEFINITION: [definition] PURPOSE: [purposes in cosmetics]"
                },
                {
                    "role": "user", 
                    "content": f"Research this cosmetic ingredient: {ingredient}"
                }
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        result = response.choices[0].message.content
        return jsonify({"result": result})
        
    except Exception as e:
        print(f"Error: {e}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Failed to decode ingredient: {str(e)}"}), 500