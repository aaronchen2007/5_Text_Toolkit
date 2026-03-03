# Local model used: Phi-3-mini-4k-instruct-q4

import os
import json
import re
import requests ## This is a tool for making HTTP requests in python
from dotenv import load_dotenv
from openai import OpenAI

# ============================================================
# STEP 0: Supporing functions
# ============================================================
## Load .env file for API key
load_dotenv()

## Function for checking if llama.cpp server is running
def check_llama_server():
    try:
        response = requests.get("http://localhost:8080")
        ### HTTP response status code, 200 means it was successful
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False
## Word count function
def word_count(text):
    words = text.split()
    return len(words)
## Validate text, check for text that are too long or too short
def validate_text(text, min_length, max_length, action):
    if not text:            
        print("\nNo text provided. Please try again.\n")                    
    elif word_count(text) < min_length:                    
        print("\nThe text provided is too short for "+action+". Plase try again")
    elif word_count(text) > max_length:
        print("\nThe text is too long. Please provide a shorter text.")
    else:
        return True

# ============================================================
# STEP 1: Configuration
# ============================================================

## Welcoming statement
print("\n" + "=" * 50)
print("Welcome to text_tookit, please choose which model would you like to use (local/OpenAI API): ")

## User chooses to call local model or OpenAI API 
while True:
    model = input("Model: ").strip().lower()

    if model == "local":
        if check_llama_server():
            client = OpenAI(base_url="http://localhost:8080", api_key="not-needed")
            MODEL = "local-model"
            print("Using local model")
            break
        ### If llama.cpp server was not loaded, prompt the user to do so
        else:
            print("\nERROR: llama.cpp server is not running")
            print("\n### DON'T FORGET TO START LLAMA.CPP SERVER ###")
            print("\nStart your llama.cpp server or try using OpenAI API calls")
            continue
    elif model == "openai api":
        MODEL = "gpt-4o-mini"
        ### Check for API key in .env file
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("ERROR: OPENAI_API_KEY not set in environment or .env file.")
            print("\n### DON'T FORGET TO SET API KEY OR DOTENV FILE ###")
            exit(1)
        client = OpenAI(api_key=api_key)
        print("Using OpenAI API call")
        break
    else:
        print("\n Invalid input, please choose model from: local / OpenAI API")

## Absolute path for prompt files.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# ============================================================
# STEP 2: Load prompt templates
# ============================================================

## Load a prompt file from the directory gotten above from SCRIPT_DIR
def load_file(filename: str) -> str:
    filepath = os.path.join(SCRIPT_DIR, filename)
    ### Read the prompt file
    with open(filepath, "r") as f:
        return f.read().strip()

## Variable names for prompts for different functions
SUMMARIZE_PROMPT = load_file("_summarize.txt")
CLASSIFY_PROMPT = load_file("_classify.txt")
EXTRACT_PROMPT = load_file("_extract.txt")
SENTIMENT_PROMPT = load_file("_sentiment.txt")
TRANSLATION_PROMPT = load_file("_translation.txt")
GENERATION_PROMPT = load_file("_generation.txt")

print(f"Loaded prompts from {SCRIPT_DIR}")

# ============================================================
# STEP 3: LLM call function
# ============================================================

## Calls the LLM
## The model used depends on the user's choice of MODEL above in STEP 2
def call_llm(prompt: str, temperature: float = 0.3) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature
    )
    return response.choices[0].message.content

# ============================================================
# STEP 4: Text operations implementation
# ============================================================

## Summarize text
def summarize(text: str, length: str = "2-3 sentences") -> str:
    prompt = SUMMARIZE_PROMPT.format(text=text, length=length)
    return call_llm(prompt)

## Classify text
def classify(text: str, categories: list) -> str:
    ### Categories are inputted by the user
    categories_str = "\n".join(f"- {cat}" for cat in categories)
    prompt = CLASSIFY_PROMPT.format(categories=categories_str, text=text)
    response = call_llm(prompt).strip()
    ### Validate response is a valid category
    response_lower = response.lower()
    for cat in categories:
        if cat.lower() == response_lower:
            return cat
        if cat.lower() in response_lower:
            return cat
    return "Sorry, I could not categorize the text into the categories your provided. " + response  # Return raw if no match

## Extract from text
def extract(text: str, fields: list) -> dict:
    ### Fields are inputted by the user
    fields_str = "\n".join(f"- {field}" for field in fields)
    prompt = EXTRACT_PROMPT.format(fields=fields_str, text=text)
    try:
        response = call_llm(prompt)
        if not response:
            raise ValueError("No response received from LLM.")
        #### Parse the JSON response
        extracted_data = parse_json_response(response)
        #### Validate that extracted fields exist in the original text
        validated_data = {}
        for field, value in extracted_data.items():
            if value and re.search(re.escape(value), text, re.IGNORECASE):
                validated_data[field] = value
            else:
                print(f"Sorry, I could not find '{field}' in the original text.")
        return validated_data
    except ValueError as e:
        print(f"Error: {e}")
        return {}

## Detect sentiment from text
def sentiment(text: str) -> dict: 
    prompt = SENTIMENT_PROMPT.format(text = text)
    response = call_llm(prompt)
    return parse_json_response(response)

## Extract json from LLM's response
def parse_json_response(response: str) -> dict:
    ### Try direct parse
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        pass

    ### Try markdown code block
    match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', response)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    ### Try to find object pattern
    match = re.search(r'\{[\s\S]*\}', response)
    if match:
        return json.loads(match.group(0))

    raise ValueError(f"Could not parse JSON from: {response[:100]}...")

## Generate text
def generate(topic: str, length: str) -> str:
    prompt = GENERATION_PROMPT.format(topic = topic, length=length)
    return call_llm(prompt)

## Translate text
def translate(text: str, language: str) -> str:
    prompt = TRANSLATION_PROMPT.format(text = text, language = language)
    return call_llm(prompt)

# ============================================================
# STEP 5: Interactive interface
# ============================================================

## Get multi-line input from user
def get_multiline_input(prompt: str) -> str:
    print(prompt)
    lines = []
    while True:
        line = input("> ")
        if not line:
            break
        lines.append(line)
    return "\n".join(lines)

## Get input from user
def get_input(min_length, max_length, action):
    while True:
    #### Provide the user another method for text input
        print("\nFor longer texts, you may want to use a .txt file instead")
        use_file=input("\nIf you would like to do so, enter 'yes' or 'y'. Otherwise, type any key: ")
        use_file=use_file.lower()
    #### If the user wants to use a text file, the following would run
        if use_file=="yes" or use_file=="y":
            while True:
                print("\nPlease create a text file within the same folder.")
                text_file_name=input("\nProvide your file name (Ex: text.txt): ")
                filepath=os.path.join(SCRIPT_DIR,text_file_name)
                ##### Checks if the file exists
                if os.path.isfile(filepath):
                    text=load_file(text_file_name)
                    ###### Validates the text in the text file
                    if validate_text(text, min_length, max_length, action):
                        break
                else:
                    print("\nCan't find text file. Please try again.")
    #### Otherwise, a normal terminal input would run
        else:
            while True:
                text=get_multiline_input("Enter text (end with empty line):")
                if validate_text(text, min_length, max_length, action):
                    break
        break
    return text

## Main function
def main():
    print("\n" + "=" * 50)
    while True:
        print("\nWhat would you like me to do? Choose from: Summarize / Classify / Extract / Sentiment / Generate / Translate / exit.")
        operation = input("Operation: ").strip().lower()
        if operation in ["quit", "exit", "q", "exi", "e"]:
            print("Goodbye!")
            break
        # ================================================== #
        ### Summarize text
        elif operation == "summarize":
            text = get_input(50,1000,"summarization")
            #### Asks for the length of summary    
            print("\nHow long should the summary be? Ex: 1 paragraph / 3 sentences / 5 bullet points")    
            length = input("\nLength: ").strip()
            #### Default summary length
            if not length:
                length = "2-3 sentences"
            print("\nSummarizing...")
            try:
                result = summarize(text, length)
                print(f"\nSUMMARY:\n{result}\n")
            except Exception as e:
                print(f"Error: {e}\n")

        # ================================================== #
        ### Classify text
        elif operation == "classify":
            #### Asks for categories
            categories_str = input("Categories (comma-separated): ").strip()
            #### Validate categories
            if not categories_str:
                print("No categories provided.\n")
                continue
            categories = [c.strip() for c in categories_str.split(",")]
            text = get_input(1,1000,"classification")
            print("\nClassifying...")
            try:
                result = classify(text, categories)
                print(f"\nCLASSIFICATION: {result}\n")
            except Exception as e:
                print(f"Error: {e}\n")

        # ================================================== #
        ### Extract text
        elif operation == "extract":
            #### Asks for fields
            fields_str = input("Fields to extract (comma-separated): ").strip()
            #### Validate fields
            if not fields_str:
                print("No fields provided.\n")
                continue
            fields = [f.strip() for f in fields_str.split(",")]
            text = get_input(1,1000,"extraction")
            print("\nExtracting...")
            try:
                result = extract(text, fields)
                print("\nEXTRACTED:")
                print(json.dumps(result, indent=2))
                print()
            except Exception as e:
                print(f"Error: {e}")

        # ================================================== #
        ### Detect sentiment in text
        elif operation == "sentiment":
            text = get_input(1,1000,"sentiment detection")
            print("\nAnalyzing sentiment...")
            try:
                result = sentiment(text)
                print("\nSENTIMENT ANALYSIS:")
                print(json.dumps(result, indent=2))
                print()
            except Exception as e:
                print(f"Error: {e}\n")
        # ================================================== #
        ### Generate text      
        elif operation == "generate":
            print("\nWhat would you like me to generate? Enter a topic or prompt.")
            #### Asks for topic for generation
            while True:
                topic = input("Topic / prompt: ").strip()
                if not topic:
                    continue
                else:
                    break
            #### Asks for length of text generation
            while True:
                length = input("Length (Ex: 1 paragraph / 3 sentences / 5 bullet points / 100 words): ").strip()
                if not length:
                    print("Invalid length, please try again")
                else:
                    break
            print("\nGenerating text...")
            try:
                result = generate(topic,length)
                print("\n TEXT GENERATED:")
                print(result)
            except Exception as e:
                print(f"Error: {e}\n")
        # ================================================== #
        ### Translate
        elif operation == "translate":
            text = get_input(1,1000,"translation")
            language = "English"
            while True:
                print("\nWhat language would you like me to translate the text into?")
                print("\nChoose from: English / French / Spanish / German / Simplified Chinese / Traditional Chinese / Japanese / Russian / Italian / Portuguese / Polish")
                supported_language = ["English", "French", "Spanish", "German", "Simplified Chinese", "Traditional Chinese", "Japanese", "Russian", "Italian", "Portuguese", "Polish"]
                language = input("Language: ").strip()
                if language not in supported_language:
                    print("Sorry, language not supported")
                else:
                    break    
            print("\nTranslating text...")
            try:
                result = translate(text,language)
                print("\nTRANSLATION:")
                print(result)
            except Exception as e:
                print(f"Error: {e}\n")
        else:
            print("Unknown operation. Try: summarize, classify, extract, sentiment, generate,  translate, exit\n")


if __name__ == "__main__":
    main()

