# ImageUploader 
<p>handwritten_note_parser_prd.md</p>
<p>Aim of this file is to direct what is required</p>

## Database
PostgreSQL
hosted app on docker container exposed port 0.0.0.0:5432

Table parsed_images
Schema
    - id UUID auto generate
    - image file path string not null
    - image text Text nullable
    - created_at timestamp default now()

## Backend
### ORM 
SQLmodel 
    - Engine Initializer (static on boot)
    - ParsedImageEntity
    - ParsedImageRepo

### API
Fast API (Called by a trigger on file system on successfull upload)
    - ParseTextOfFile - S2S , rquest [file path] response [Test]

### LLM 
Any Vision-capable model (e.g., GPT-4o, Claude 3.5 Sonnet, or Gemini 1.5 Pro)
- **Service Layer:**
    - `LLMService` interface
    - `OpenAIImageParser` implementation
    - `process_image(image_bytes: bytes) -> str` method
    - Read Bytes[] and decode text

### Frontend
React with TS
    - Component for file upload.. 

### FileSystem 
Prod S3, Dev local C:/temp/testpath