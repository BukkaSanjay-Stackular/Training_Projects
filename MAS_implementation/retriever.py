
class Retriever:
    """
    Retrieves relevant facts and conversations from memory
    based on keyword matching with the user query.
    """
    
    def __init__(self, memory_store):
        """
        Initialize retriever with a memory store reference.
        
        Args:
            memory_store: MemoryStore instance to search through
        """
        self.memory = memory_store
    
    def retrieve_facts(self, query):
        """
        Search for facts relevant to the query.
        Uses simple keyword matching (case-insensitive).
        
        Args:
            query (str): User query/question
        
        Returns:
            list: Matching facts from memory
        """
        return self.memory.search_facts(query)
    
    def retrieve_conversations(self, query):
        """
        Search for past conversations relevant to the query.
        Uses simple keyword matching (case-insensitive).
        
        Args:
            query (str): User query/question
        
        Returns:
            list: Matching conversation entries
        """
        return self.memory.search_conversations(query)
    
    def build_facts_context(self, facts):
        """
        Format facts into readable context string.
        
        Args:
            facts (list): List of fact strings
        
        Returns:
            str: Formatted facts text
        """
        if not facts:
            return "No relevant facts available."
        return "\n".join([f"• {fact}" for fact in facts])
    
    def build_conversations_context(self, conversations):
        """
        Format conversations into readable context string.
        
        Args:
            conversations (list): List of conversation dicts
        
        Returns:
            str: Formatted conversations text
        """
        if not conversations:
            return "No relevant past conversations."
        
        text = ""
        for convo in conversations:
            text += f"User: {convo['user']}\n"
            text += f"Assistant: {convo['assistant']}\n\n"
        return text.strip()
