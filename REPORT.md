# Project Report

#### The Team members

Arkar Thurein
arkar.thurein@epita.fr
Github User:Arkar Thurein (AgentAK2007)
---

#### Initial Design

* initial architecture
As recommended, I chose a Python-based web application utilizing Streamlit for the frontend interface and ChromaDB for local vector storage.
* assumptions
I assumed standard Google Gemini API models like gemini-1.5-flash and text-embedding-004 would be universally accessible on all free-tier API keys.
* technical choices
Python as the primary backend language and I chose Streamlit because it allowed me to easily test the chat interfaces quickly without needing a separate frontend framework like React.
---

#### Engineering Decisions

For each major decision:

* what alternatives were considered?
* why was this solution chosen?
Decision 1: Model Selection and API Handling
Alternatives considered: Hardcoding specific model names compared to fetching them as they change.

Why this solution was chosen: I initially hardcoded the newest models, but got 404 errors. So I chose to use genai.list_models() to fetch and select the first available model that my specific API key had access to, to make sure the app does not crash due to model deprecation.
---

#### Who Did What?

* Document how the project was originally divided among each team member.
* Document how responsibilities possibly evolved over time.

---

#### AI Collaboration

Document how AI tools were used.

* What tools were used for what purposes?
Visual Studio Code Copilot used to learn, design, debug, implement , test and document. Mainly helped me write the initial Streamlit UI and the logic for PyPDF.
* How did AI influence design and implementation decisions?
I asked the AI during error-handling, when the app crashed due to API limits, the AI suggested the dynamic model-fetching loop, which changed how the app initializes the Gemini client.
* How did AI impact your learning and development process?
It allowed me to build a working prototype very quickly, but it also forced me to learn how to read the stack traces when the generated code used outdated libraries.
* How did you evaluate AI-generated suggestions?
I evaluated them by running them immediately in the .venv environment and testing if it works or not, like if the UI broke or an error was thrown, I knew the suggestion was wrong.
* How did you detect and handle AI errors or limitations?
I detected errors directly through the terminal logs and when I got stuck or didn't understand, I handled the the errors by pasting the exact error messages back into the chat to force the AI to correct its own outdated assumptions.

---

#### Failures and Iterations

Document:

* what failed?
My previous attempts to process PDFs and generate text failed with 404 not found errors.
* what surprised you?
I was surprised that official documentation and AI suggestions continuously recommended models (text-embedding-004 and gemini-1.5-flash) that were locked and didn't work for my specific API key tier.
* what required redesign?
My entire API communication layer required a redesign. I had to completely remove the system_instruction setup and build dynamic model-fetching system which the AI recommended to connect to ChromaDB and Gemini.

---

#### “When AI Failed or Was Wrong”

Document cases where AI-generated advice, code, or explanations were:

* incomplete
* misleading
* incorrect
* inefficient
When I first tested the webapp, the AI provided a clean script using CHAT_MODEL = "gemini-1.5-flash" and EMBEDDING_MODEL = "models/text-embedding-004". This was very misleading because it looked correct but crashed the app. It also confidently told me to use system_instruction for my prompts.
Explain how you detected the issue and how you resolved it.
I detected this when the Streamlit UI gave me 404 error box. I resolved it by learning abit of the deprecation of the models while questioning the AI, switching the embedding to gemini-embedding-001, and redoing the prompt architecture to support gemini-1.0-pro without system instructions.

---

#### Lessons Learned

Reflect on:

* technical growth
I reinforced my learnings on how to manage Python virtual environments, integrate a local vector database (ChromaDB), and handle API calls.
* workflow improvements
Testing small blocks of code over and over rather than asking the AI to work on a massive file all at once (leads to multiple errors that get fixed BUT continue creating more errors)
* Strengths and limitations of AI-assisted development
AI is very fast and useful for writing the skeleton or "boilerplate" UI code (like Streamlit layouts). But it has limitations like its knowledge of API versions is outdated, so the user has to intervene to fix the conflicts from multiple versions.


# Layer 2 - The Engineering Challenge (B)
"First Attempt:
Prompt Used: Generate a quiz.
Result/Failure: The AI generated 15 questions. It did not format all of them as multiple choice, making it hard to take the quiz. It also felt too long and unstructured.

Second Attempt:
Prompt Used: Format your response as a multiple-choice quiz. Provide exactly 3 questions based on the text, followed by an answer key at the very bottom.
Result/Success: The output improved more. It now gives 3 properly formatted multiple-choice questions and a clear answer key at the end with less messy formatting and making it highly usable."
Third Attempt:
Prompt Used: Format your response as a multiple-choice quiz. Provide exactly 3 questions strictly based ONLY on the provided text. If the text does not contain enough information for 3 questions, state 'Not enough context'. Include an answer key at the bottom with a brief explanation for each correct answer.
Result/Failure: The output improved because the AI stopped referencing information from outside sources and the explanations in the answer key were matched the uploaded source. However, I still had to verify/check myself if the explanations actually came from my uploaded sources.

Fourth Attempt:
Prompt Used: You are an expert educator. Format your response as a multiple-choice quiz with exactly 3 questions based ONLY on the provided context. For each question, provide 4 options (A, B, C, D). At the bottom, provide an Answer Key. In the Answer Key, include the correct option, a small explanation, and quote the exact sentence from the context(the source) that proves the answer.
Result/Success: I think this is the best prompt I can give the chatbot. By forcing the AI to quote the exact source sentence in the answer key, it makes it much more reliable. 