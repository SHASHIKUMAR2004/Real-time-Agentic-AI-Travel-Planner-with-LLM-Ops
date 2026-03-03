# backend/ai/itinerary_generator.py
from .utils import call_groq_llm
from .translator import generate_multilingual_content

def generate_itinerary(days: int, interests: str, language: str, destination: str = None) -> str:
    """
    Generate a detailed travel itinerary for Telangana in the specified language
    """
    
    # Create enhanced prompt for better tourism content
    base_prompt = f"""Create a detailed {days}-day travel itinerary for Telangana, India based on the user's interest in {interests}. 

Include:
1. Day-wise activities and destinations
2. Local cultural experiences and traditions
3. Traditional Telangana cuisine recommendations with specific dish names
4. Historical sites and monuments with brief descriptions
5. Natural attractions and scenic spots
6. Shopping recommendations for local crafts and souvenirs
7. Transportation tips between locations
8. Best times to visit each place
9. Estimated costs for activities and meals
10. Local customs and etiquette tips

{f"Focus specifically on {destination} and surrounding areas." if destination else "Focus on authentic Telangana experiences including places like Hyderabad, Warangal, Khammam, and other significant destinations."}

Make it engaging, informative, and practical for tourists. Include specific place names, timings, and contact information where relevant.

Respond in English and make it comprehensive and well-structured."""

    try:
        # Generate content in English first
        print(f"🎯 Generating itinerary in English...")
        english_content = call_groq_llm(base_prompt)
        
        # Translate to target language if needed
        if language.lower() != "english":
            print(f"🌐 Translating to {language}...")
            try:
                translated_content = generate_multilingual_content(english_content, language)
                if translated_content and len(translated_content) > 50:  # Check if translation was successful
                    return translated_content
                else:
                    print(f"⚠️ Translation failed or too short, returning English content")
                    return english_content
            except Exception as translation_error:
                print(f"❌ Translation error: {translation_error}")
                print(f"📝 Returning English content as fallback")
                return english_content
        else:
            return english_content
            
    except Exception as e:
        print(f"Error generating itinerary: {e}")
        return f"Error generating itinerary: {str(e)}"

def generate_place_description(place_name: str, language: str) -> str:
    """
    Generate a detailed description of a specific place in Telangana
    """
    base_prompt = f"""Provide a detailed, engaging description of {place_name} in Telangana, India. Include:

1. Historical significance and background
2. What makes it special and worth visiting
3. Best time to visit
4. How to reach there
5. What to see and do
6. Local cuisine and food recommendations
7. Cultural significance
8. Photography tips
9. Nearby attractions
10. Practical visitor information

Make it informative, engaging, and helpful for tourists planning to visit this place.

Respond in English with rich details and practical information."""

    try:
        print(f"🎯 Generating place description in English...")
        english_content = call_groq_llm(base_prompt)
        
        if language.lower() != "english":
            print(f"🌐 Translating place description to {language}...")
            try:
                translated_content = generate_multilingual_content(english_content, language)
                if translated_content and len(translated_content) > 30:  # Check if translation was successful
                    return translated_content
                else:
                    print(f"⚠️ Translation failed or too short, returning English content")
                    return english_content
            except Exception as translation_error:
                print(f"❌ Translation error: {translation_error}")
                print(f"📝 Returning English content as fallback")
                return english_content
        else:
            return english_content
            
    except Exception as e:
        print(f"Error generating place description: {e}")
        return f"Error generating description: {str(e)}"