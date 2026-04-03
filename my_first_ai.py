# my_first_ai.py - Version corrigée
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

# Initialiser Ollama
llm = ChatOllama(
    model="llama3.2:3b",  # ou "phi3:mini" si vous l'avez
    temperature=0.7,
)

# Système de mémoire simple
store = {}

def get_session_history(session_id: str):
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]

# Créer le prompt avec historique
prompt = ChatPromptTemplate.from_messages([
    ("system", "Vous êtes un assistant IA utile, amical et concis."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])

# Créer la chaîne
chain = prompt | llm

# Ajouter la mémoire
conversation = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)

# Configuration de session
config = {"configurable": {"session_id": "user1"}}

# Boucle de conversation
print("=== Chatbot avec Ollama ===")
print("Tapez 'quit', 'exit' ou 'bye' pour quitter\n")

while True:
    user_input = input("Vous: ")
    
    if user_input.lower() in ['quit', 'exit', 'bye']:
        print("Au revoir !")
        break
    
    response = conversation.invoke(
        {"input": user_input},
        config=config
    )
    
    print(f"Assistant: {response.content}\n")