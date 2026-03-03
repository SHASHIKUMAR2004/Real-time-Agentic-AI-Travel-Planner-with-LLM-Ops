#!/usr/bin/env python3
"""
Test script for multilingual functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai.translator import translate_text, generate_multilingual_content, chunk_text
from ai.itinerary_generator import generate_itinerary, generate_place_description

def test_translation():
    """Test basic translation functionality"""
    print("🧪 Testing Translation Functionality...")
    
    test_text = "Welcome to Telangana! This is a beautiful state in India."
    
    try:
        # Test Telugu translation
        telugu_text = translate_text(test_text, "Telugu")
        print(f"✅ English -> Telugu: {telugu_text}")
        
        # Test Hindi translation
        hindi_text = translate_text(test_text, "Hindi")
        print(f"✅ English -> Hindi: {hindi_text}")
        
        # Test Urdu translation
        urdu_text = translate_text(test_text, "Urdu")
        print(f"✅ English -> Urdu: {urdu_text}")
        
        return True
    except Exception as e:
        print(f"❌ Translation test failed: {e}")
        return False

def test_chunking():
    """Test text chunking functionality"""
    print("\n🧪 Testing Text Chunking...")
    
    # Create a long test text
    long_text = "This is a very long text. " * 50  # Repeat to make it long
    
    try:
        chunks = chunk_text(long_text, max_chunk_size=200)
        print(f"✅ Text chunked into {len(chunks)} pieces")
        for i, chunk in enumerate(chunks[:3]):  # Show first 3 chunks
            print(f"   Chunk {i+1}: {chunk[:50]}...")
        return True
    except Exception as e:
        print(f"❌ Chunking test failed: {e}")
        return False

def test_itinerary_generation():
    """Test itinerary generation in different languages"""
    print("\n🧪 Testing Itinerary Generation...")
    
    try:
        # Test English itinerary (short)
        print("Testing English itinerary...")
        english_itinerary = generate_itinerary(2, "food", "English", "Hyderabad")
        print(f"✅ English Itinerary (first 200 chars): {english_itinerary[:200]}...")
        
        # Test Hindi itinerary
        print("Testing Hindi itinerary...")
        hindi_itinerary = generate_itinerary(2, "food", "Hindi", "Hyderabad")
        print(f"✅ Hindi Itinerary (first 200 chars): {hindi_itinerary[:200]}...")
        
        return True
    except Exception as e:
        print(f"❌ Itinerary generation test failed: {e}")
        return False

def test_place_description():
    """Test place description generation"""
    print("\n🧪 Testing Place Description Generation...")
    
    try:
        # Test English description
        print("Testing English place description...")
        english_desc = generate_place_description("Charminar", "English")
        print(f"✅ English Description (first 200 chars): {english_desc[:200]}...")
        
        # Test Hindi description
        print("Testing Hindi place description...")
        hindi_desc = generate_place_description("Charminar", "Hindi")
        print(f"✅ Hindi Description (first 200 chars): {hindi_desc[:200]}...")
        
        return True
    except Exception as e:
        print(f"❌ Place description test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Multilingual Functionality Tests...\n")
    
    # Run tests
    translation_ok = test_translation()
    chunking_ok = test_chunking()
    itinerary_ok = test_itinerary_generation()
    place_desc_ok = test_place_description()
    
    print("\n📊 Test Results:")
    print(f"Translation: {'✅ PASS' if translation_ok else '❌ FAIL'}")
    print(f"Chunking: {'✅ PASS' if chunking_ok else '❌ FAIL'}")
    print(f"Itinerary Generation: {'✅ PASS' if itinerary_ok else '❌ FAIL'}")
    print(f"Place Description: {'✅ PASS' if place_desc_ok else '❌ FAIL'}")
    
    if all([translation_ok, chunking_ok, itinerary_ok, place_desc_ok]):
        print("\n🎉 All tests passed! Multilingual functionality is working correctly.")
    else:
        print("\n⚠️ Some tests failed. Please check the error messages above.") 