from typing import List
from pydantic import  BaseModel,Field

class Reflection(BaseModel):
    missing: str=Field(description="Critique f what is missing.")
    superfluous: str=Field(description="Critique of what is superfluous")


class AnswerQuestion(BaseModel):
    """Answer the question."""
    answer: str=Field(description="~250 word detialed answer to the question.")
    reflection: Reflection=Field(description="Your reflection on the initial answer.")
    search_queries:List[str]=Field(
        description="1-3 search queries for reasoning improvemnts to address the critique of your answer."
    )

class ReviseAnswer(AnswerQuestion):
    """Revised your original answer to your question."""

    references:List[str]=Field(
        description="Citations motivating your updated answer."
    )