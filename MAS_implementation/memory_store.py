# ========================================
# MEMORY STORE MODULE
# ========================================
# Stores and retrieves facts and conversations.
# This is the core memory component of the MAS.

class MemoryStore:
    """
    Simple in-memory storage for facts and conversations.
    Supports keyword-based searching.
    """
    
    def __init__(self):
        """
        Initialize empty memory lists.
        """
        self.facts = []
        self.conversations = []
    
    def add_fact(self, fact):
        """
        Add a fact to memory.
        Facts are static information about the user or world.
        
        Args:
            fact (str): A fact to remember
        
        Example:
            memory.add_fact("User likes Python")
        """
        self.facts.append(fact)
    
    def add_conversation(self, user, assistant):
        """
        Add a conversation turn to memory.
        Stores what the user asked and how the assistant responded.
        
        Args:
            user (str): User's message/question
            assistant (str): Assistant's response
        
        Example:
            memory.add_conversation("What's my name?", "Your name is Sanjay")
        """
        self.conversations.append({
            "user": user,
            "assistant": assistant
        })
    
    def get_facts(self):
        """
        Retrieve all stored facts.
        
        Returns:
            list: All facts in memory
        """
        return self.facts
    
    def get_conversations(self):
        """
        Retrieve all stored conversations.
        
        Returns:
            list: All conversations in memory (each is a dict with 'user' and 'assistant')
        """
        return self.conversations
    
    def search_facts(self, query):
        """
        Search facts for keyword matches (case-insensitive).
        Returns any fact that contains ANY word from the query.
        
        Args:
            query (str): Search query
        
        Returns:
            list: Matching facts
        
        Example:
            search_facts("What's my name?")  # Query: "what's my name?"
                                               # Matches facts with: what, my, or name
        """
        results = []
        query_lower = query.lower()
        query_words = query_lower.split()
        
        for fact in self.facts:
            fact_lower = fact.lower()
            # Check if any word from query appears in this fact
            if any(word in fact_lower for word in query_words):
                results.append(fact)
        
        return results
    
    def search_conversations(self, query):
        """
        Search conversations for keyword matches (case-insensitive).
        Searches both user questions and assistant responses.
        
        Args:
            query (str): Search query
        
        Returns:
            list: Matching conversation entries
        
        Example:
            search_conversations("Python")  # Finds conversations mentioning Python
        """
        results = []
        query_lower = query.lower()
        query_words = query_lower.split()
        
        for convo in self.conversations:
            # Combine user and assistant text
            combined = (convo["user"] + " " + convo["assistant"]).lower()
            
            # Check if any word from query appears
            if any(word in combined for word in query_words):
                results.append(convo)
        
        return results
    
