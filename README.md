# Text Toolkit
- Text Toolkit is a command-line based text processing toolkit powered by LLMs.
- It Supports both local models (llama.cpp) and OpenAI API models.

## Features
Text Toolkit has 6 core text operations:
- Summarization
- Classification
- Extraction
- Sentiment Detection
- Text Generation
- Translation

### Each operation:
- Uses a specific prompt template
- Validates input length
    - Which could be adjusted, explained further in "User Instructions"
- Formats and validates LLM output if needed
- Handles JSON parsing errors gracefully if needed

### Prompt templates
- Prompt templates are stored in separate _*.txt files and loaded when the program is running.

## Usage
### Requirements
- Python 3.8+, recommend Python 3.11+
- Libraries: `openai`, `python-dotenv`  
- **llama.cpp server** (if using local model)
  - A loaded local model
  - Running at `http://localhost:8080`
- OpenAI API key  

### Installation (may vary base on system)
#### OpenAI API
- pip install openai python-dotenv
- Create a .env file, containing
    - OPENAI_API_KEY=your_api_key_here
#### llama.cpp
- git clone https://github.com/ggerganov/llama.cpp
- download a model (I used Phi-3-mini-4k-instruct-q4)
- run the server
##### Example commands for running the model (may vary base on system)
```
cd llama.cpp  
cmake -B build  
cmake --build build --config Release
./build/bin/llama-server -m models/Phi-3-mini-4k-instruct-q4.gguf --port 8080
```
### Using the toolkit
run the python file
- python my_text_toolkit.py

### Testing files provided
- 00_prologue.txt
    - Prologue of Romeo and Juliet.
- 01.txt 
    - This is Letter 1 of Frankenstein. Longer than 1000 words.
- 03.txt
    - This is Letter 3 of Frankenstein. Less than 1000 words.

#### Model options
The user would be asked about which option they would like
- local (llama.cpp local model)
- OpenAI API (OpenAI API call)
    - The defalt model is "gpt-4o-mini", you may change this in the code
```
elif model == "openai api":
MODEL = "gpt-4o-mini"
```
#### Select operation 
The user could choose from:
- Summarize
- Classify
- Extract
- Sentiment
- Generate
- Translate

The user coudl provide input text manually or via a .txt file
##### Summarize
- User specifies summary length:
- Example: “3 sentences”, “1 paragraph”, “5 bullet points”

##### Classification
- User provides comma-separated categories.
- LLM output is validated against allowed categories

##### Extraction
- User specifies fields to extract
- LLM returns JSON
- JSON is parsed and validated
- Extracted values must appear in original text

##### Sentiment
- Returns structured JSON
- Identify the sentiment, confidence (high/medium/low), and a short explanation about the result.

##### Generate
- User provides topic
- User specifies output length
- Simple text output

##### Translate
- User input text
- User specificies which language to translate into
- Supported languages:
    - English
    - French
    - Spanish 
    - German
    - Simplified Chinese
    - Traditional Chinese
    - Japanese
    - Russian
    - Italian 
    - Portuguese
    - Polish
Note: For longer text translation, local model is not recommended.

#### Text input
The function get_input(min_length, max_length, action) is responsible for getting user input
- The parameters of the function is used for error handling, explained below.
- The user can input text using in the terminal or use a .txt file in the same folder for longer texts.

#### Validation
##### Model loading
The application checks if the API key or local model is running and prompts the user if there is an issue.
##### Text
Every operation except "Generate" has input validation.
The validate_text(text, min_length, max_length, action) function ensures:
- The text input is text
- The length is not to short. (This is mostly useful for summarization)
    - The default minimum text length for all operations except "Summarize" is 1 word
    - For "Summarize," the default is 50 words, which could be changed in text = get_input(50,1000,"summarization")
- The length is too long. 
    - The default is 1000 words, which could be change in the get_input(min_length, max_length, action) for each operation.