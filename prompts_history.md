### 29-05-2026 11:34
- **Prompt**: I am building a web application using Streamlit so write a simple skeleton app in app.py that has a sidebar for uploading files and a main area that says 'Welcome to Corpus Forge' but only add the basic UI layout, do not add any complex AI logic yet.

### 30-05-2026 01:22
- **Prompt**: Update the file uploader to accept .txt, .md, .pdf, .py, and .js files. Also write a helper function that reads the text from these uploaded files using PyPDF2 for PDFs and standard string reading for the others.

### 30-05-2026 04:28
- **Prompt**: Help me with integrating/writing/using ChromaDB to store the text from the uploaded documents, then add a chat interface using Streamlit's chat_message feature that lets the user ask questions, retrieves the relevant text from ChromaDB, and uses the Google Gemini API to answer.

### 31-05-2026 12:41
- **Prompt**: Looking at the `chunk_text` function you generated before, it splits the text only by character count, which cuts words in half. How can I modify this function to only split on spaces or punctuation while keeping the 150-character overlap?

### 31-05-2026 21:37
- **Prompt**: Also add a dropdown menu in the sidebar that lets the user select their 'Output Format' which are (Chat, Flashcards, or Quiz) and a slider for 'Creativity'. Next modify the Google Gemini API call to include these user preferences in the system prompt.

### 01-06-2026 23:14
- **Prompt**: Now show me how to extract the 'total_tokens' from the Google Gemini API response and display a running counter of total tokens used in the Streamlit sidebar.

### 02-06-2026 01:20
- **Prompt**: What is the difference between ChromaDB's `PersistentClient` and `EphemeralClient`?

### 02-06-2026 02:33
- **Prompt**: My app just crashed again with a `404 models/gemini-1.5-flash is not found` error. I think my API key doesn't have access to this specific model.

### 02-06-2026 06:35
- **Prompt**: I need to handle edge cases for the file uploader. Help me add error handling in `index_uploaded_files` to catch this before it crashes the embedding model.

### 02-06-2026 06:55
- **Prompt**: Document and format app.py by adding comments while removing unnecessary lines, spaces, comments, symbols etc.

### 02-06-2026 07:04
- **Prompt**: activate the journal-logger.agent.md agent and update the JOURNAL.md and prompts_history.md files WITH the new previous prompts/chat history.